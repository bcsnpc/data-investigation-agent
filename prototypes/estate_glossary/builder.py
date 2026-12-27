"""Build conservative, citation-checked question hints from saved scan JSON only.

No SDK, HTTP client, query executor, environment credential or engine import.
Drafting is extractive: the AI-authored templates below cannot invent synonyms.
Unrestricted model prose is deliberately not accepted by the validator.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import re
from pathlib import Path
from typing import Any

VERSION = "estate-glossary-v1"
RULES_VERSION = "extractive-1"
USE = {"question_hints": True, "plain_wording": True,
       "evidence": False, "verdicts": False, "live_intake": False}
COLUMN_KINDS = {"SemanticColumn", "SqlColumn", "LakehouseColumn", "WarehouseColumn"}
TABLE_KINDS = {"SemanticTable", "SqlObject", "LakehouseTable", "WarehouseTable"}
ENTRY_KINDS = COLUMN_KINDS | TABLE_KINDS | {"Measure", "ReportVisual"}


def digest(value: Any) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()


def plain(text: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[_\-]+", " ", text)).strip()


def escape(part: str) -> str:
    return part.replace("~", "~0").replace("/", "~1")


def at(value: Any, pointer: str) -> Any:
    if not pointer:
        return value
    if not pointer.startswith("/"):
        raise ValueError("JSON pointer must start with /")
    for part in pointer[1:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        value = value[int(part)] if isinstance(value, list) else value[part]
    return value


def walk(value: Any, pointer: str = ""):
    yield pointer, value
    if isinstance(value, dict):
        for key, item in value.items():
            yield from walk(item, pointer + "/" + escape(key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from walk(item, pointer + "/" + str(index))


class Scan:
    def __init__(self, document: Any):
        self.document = document
        assets = document.get("assets") if isinstance(document, dict) else document
        if not isinstance(assets, list):
            raise ValueError("Expected a saved scan asset list or {assets: [...]}")
        self.assets = {}
        for asset in assets:
            if not isinstance(asset, dict) or not isinstance(asset.get("id"), str):
                raise ValueError("Every scan item needs a string id")
            if asset["id"] in self.assets:
                raise ValueError("Duplicate scan item id")
            self.assets[asset["id"]] = asset
        self.fingerprint = digest(document)
        self.issues: list[dict] = []

    def citation(self, asset: dict, pointer: str) -> dict:
        value = at(asset, pointer)
        if not isinstance(value, (str, list)):
            raise ValueError("Cite a metadata string or expression-line list")
        return {"asset_id": asset["id"], "pointer": pointer, "quote": value}

    def verify_citation(self, citation: dict) -> bool:
        try:
            return (set(citation) == {"asset_id", "pointer", "quote"}
                    and at(self.assets[citation["asset_id"]], citation["pointer"])
                    == citation["quote"])
        except (KeyError, IndexError, TypeError, ValueError):
            return False

    def ancestor(self, asset: dict, kind: str) -> dict | None:
        seen = set()
        while asset and asset["id"] not in seen:
            seen.add(asset["id"])
            if asset.get("kind") == kind:
                return asset
            asset = self.assets.get(asset.get("parent_id"))
        return None

    def context(self, visual: dict) -> dict:
        page = self.ancestor(visual, "ReportPage")
        report = self.ancestor(visual, "Report")
        return {"report": report.get("name", "") if report else "",
                "report_id": report["id"] if report else "",
                "page": page.get("name", "") if page else "",
                "page_id": page["id"] if page else "",
                "visual_id": visual["id"]}

    def report_models(self, report_id: str) -> set[str]:
        """Parse only the model identifier, never retain a connection string."""
        ids = set()
        report = self.assets.get(report_id, {})
        metadata = report.get("metadata", {})
        for key in ("datasetId", "semanticModelId"):
            if isinstance(metadata.get(key), str):
                ids.add(metadata[key])
        for asset in self.assets.values():
            if asset.get("kind") != "DefinitionPart" or asset.get("parent_id") != report_id:
                continue
            meta = asset.get("metadata", {})
            if meta.get("path") != "definition.pbir":
                continue
            try:
                ref = json.loads(meta["content"])["datasetReference"]
            except (KeyError, TypeError, ValueError):
                continue
            conn = ref.get("byConnection", {})
            for key in ("semanticModelId", "datasetId"):
                if isinstance(conn.get(key), str):
                    ids.add(conn[key])
            match = re.search(r"(?:^|;)\s*semanticmodelid\s*=\s*\"?([^;\"]+)",
                              conn.get("connectionString", ""), re.I)
            if match:
                ids.add(match[1].strip())
        return ids


def expression(metadata: dict) -> str:
    value = metadata.get("expression", metadata.get("computed_definition", "")) or ""
    return "\n".join(value) if isinstance(value, list) else str(value)


def meaning_for(kind: str, name: str, metadata: dict) -> tuple[str, str | None]:
    description = metadata.get("description")
    if isinstance(description, str) and description.strip():
        return " ".join(description.split()), "description"
    expr = expression(metadata)
    if expr:
        match = re.fullmatch(r"SUM\(\s*(?:'([^']+)'|([\w]+))\[([^\]]+)\]\s*\)", expr, re.I)
        if match:
            return "Sum of " + plain(match[3]) + ".", "expression"
        return "Calculated field; the saved definition specifies the calculation.", (
            "expression" if "expression" in metadata else "computed_definition")
    if kind == "ReportVisual":
        return "Report visual; its saved field bindings are listed below.", None
    if kind in TABLE_KINDS:
        is_view = "VIEW" in str(metadata.get("type_desc", "")).upper()
        return ("View" if is_view else "Table") + " containing the scanned columns.", None
    return "Field named " + plain(name) + "; no description was recorded.", None


def add_word(entry: dict, word: str, source: str, citations: list, context: dict | None = None):
    if not isinstance(word, str) or not word.strip():
        return
    alias = {"word": word.strip(), "source": source,
             "context": context or {}, "citations": citations}
    if alias not in entry["user_words"]:
        entry["user_words"].append(alias)


def make_entry(scan: Scan, asset: dict, *, column: dict | None = None,
               column_index: int = 0) -> dict:
    kind = asset["kind"] if column is None else "EmbeddedColumn"
    metadata = asset.get("metadata", {}) if column is None else column
    name = str(asset.get("name", "")) if column is None else str(column["name"])
    prefix = "" if column is None else "/metadata/columns/" + str(column_index)
    name_path = "/name" if column is None else prefix + "/name"
    cite = scan.citation(asset, name_path)
    parent = scan.assets.get(asset.get("parent_id"), {})
    technical = (parent.get("name", "") + "." + name
                 if kind in COLUMN_KINDS | {"Measure"} and parent else name)
    if column is not None:
        technical = asset["name"] + "." + name
    meaning, meaning_key = meaning_for(kind, name, metadata)
    citations = [cite]
    if meaning_key:
        citations.append(scan.citation(asset, (prefix or "/metadata") + "/" + meaning_key))
    eid = asset["id"] if column is None else asset["id"] + "#column/" + escape(name)
    entry = {"id": eid, "asset_id": asset["id"], "kind": kind,
             "technical_name": technical, "plain_name": plain(name),
             "meaning": meaning, "definition": expression(metadata),
             "status": "AI-drafted", "draft_method": "AI-authored extractive templates; no provider call",
             "use": dict(USE), "citations": citations, "user_words": []}
    add_word(entry, plain(name), "technical name", [cite])
    for key in ("displayName", "caption"):
        if isinstance(metadata.get(key), str):
            add_word(entry, metadata[key], key,
                     [scan.citation(asset, (prefix or "/metadata") + "/" + key)])
    synonyms = metadata.get("synonyms", [])
    if isinstance(synonyms, list):
        for i, word in enumerate(synonyms):
            if isinstance(word, str):
                add_word(entry, word, "recorded synonym", [scan.citation(
                    asset, (prefix or "/metadata") + "/synonyms/" + str(i))])
    return entry


def projection_target(projection: dict) -> tuple[str, str, str] | None:
    field = projection.get("field", {})
    # Only explicit Column/Measure expressions. Never parse queryRef as proof.
    for kind in ("Column", "Measure"):
        ref = field.get(kind, {})
        entity = ref.get("Expression", {}).get("SourceRef", {}).get("Entity")
        prop = ref.get("Property")
        if isinstance(entity, str) and isinstance(prop, str):
            return kind, entity, prop
    return None


def visual_title(asset: dict) -> tuple[str, str] | None:
    base = "/metadata/visual/visualContainerObjects/title"
    try:
        titles = at(asset, base)
    except (KeyError, TypeError):
        return None
    for i, title in enumerate(titles):
        props = title.get("properties", {})
        show = props.get("show", {}).get("expr", {}).get("Literal", {}).get("Value")
        if str(show).lower() == "false":
            continue
        pointer = base + f"/{i}/properties/text/expr/Literal/Value"
        try:
            text = at(asset, pointer)
        except (KeyError, TypeError):
            continue
        if isinstance(text, str) and len(text) >= 2 and text.startswith("'") and text.endswith("'"):
            return text[1:-1].replace("''", "'"), pointer
    return None


def draft(scan: Scan) -> list[dict]:
    entries = {}
    for asset in scan.assets.values():
        if asset.get("kind") in ENTRY_KINDS:
            entry = make_entry(scan, asset)
            entries[entry["id"]] = entry
    explicit = {(x.get("parent_id"), x.get("name")) for x in scan.assets.values()
                if x.get("kind") in COLUMN_KINDS}
    for asset in scan.assets.values():
        if asset.get("kind") not in TABLE_KINDS:
            continue
        for index, col in enumerate(asset.get("metadata", {}).get("columns", [])):
            if isinstance(col, dict) and isinstance(col.get("name"), str) and (
                    asset["id"], col["name"]) not in explicit:
                entry = make_entry(scan, asset, column=col, column_index=index)
                entries[entry["id"]] = entry
    fields = []
    for asset in scan.assets.values():
        if asset.get("kind") not in {"SemanticColumn", "Measure"}:
            continue
        table = scan.assets.get(asset.get("parent_id"), {})
        model = scan.ancestor(asset, "SemanticModel")
        fields.append((asset, table.get("name"), model))
    for asset in scan.assets.values():
        if asset.get("kind") != "ReportVisual":
            continue
        entry = entries[asset["id"]]
        context = scan.context(asset)
        title = visual_title(asset)
        if title and title[0]:
            entry["plain_name"] = title[0]
            entry["citations"].append(scan.citation(asset, title[1]))
            add_word(entry, title[0], "visual title", [scan.citation(asset, title[1])], context)
        visual = asset.get("metadata", {}).get("visual", {})
        states = visual.get("query", {}).get("queryState", {})
        projections = []
        for path, item in walk(states, "/metadata/visual/query/queryState"):
            if isinstance(item, dict) and "field" in item:
                projections.append((path, item))
        column_projections = [p for p in projections if (projection_target(p[1]) or (None,))[0] == "Column"]
        allowed_models = scan.report_models(context["report_id"])
        for path, projection in projections:
            target = projection_target(projection)
            if target is None:
                scan.issues.append({"asset_id": asset["id"], "reason": "Unsupported field expression", "pointer": path})
                continue
            kind, table, prop = target
            matches = []
            for field, table_name, model in fields:
                if field.get("kind") != ("Measure" if kind == "Measure" else "SemanticColumn"):
                    continue
                if table_name != table or field.get("name") != prop:
                    continue
                if model and (model["id"].rsplit("/", 1)[-1] in allowed_models
                              or model.get("metadata", {}).get("id") in allowed_models):
                    matches.append(field)
            if len(matches) != 1:
                scan.issues.append({"asset_id": asset["id"], "pointer": path,
                                    "reason": "Missing or ambiguous report-to-model binding",
                                    "candidate_count": len(matches)})
                continue
            field = matches[0]
            field_entry = entries[field["id"]]
            # Citation chain: label -> actual field expression -> exact scanned column.
            binding_pointer = path + "/field/" + kind + "/Property"
            bound = scan.citation(asset, binding_pointer)
            entity = scan.citation(asset, path + "/field/" + kind + "/Expression/SourceRef/Entity")
            chain = [bound, entity, scan.citation(field, "/name")]
            if isinstance(projection.get("displayName"), str):
                add_word(field_entry, projection["displayName"], "visual field caption",
                         [scan.citation(asset, path + "/displayName")] + chain, context)
            if (visual.get("visualType") == "slicer" and len(column_projections) == 1
                    and kind == "Column" and title and title[0]):
                add_word(field_entry, title[0], "slicer title",
                         [scan.citation(asset, title[1])] + chain, context)
            entry.setdefault("bound_fields", []).append({"id": field["id"],
                                                         "technical_name": field_entry["technical_name"],
                                                         "citations": chain})
    return sorted(entries.values(), key=lambda x: x["id"])


def validate(scan: Scan, candidates: list[dict]) -> tuple[list[dict], list[dict]]:
    """Closed-world support check, not an LLM judging its own prose.

    All free text must equal a licensed extract/template for the exact item.
    Aliases may be omitted, but never moved to a different column or context.
    """
    expected = {x["id"]: x for x in draft(Scan(scan.document))}
    kept, rejected, seen = [], [], set()
    for candidate in candidates:
        reason = None
        if not isinstance(candidate, dict):
            rejected.append({"id": "", "reason": "Entry is not an object"})
            continue
        eid = candidate.get("id")
        if eid not in expected:
            reason = "Unknown scan entry"
        elif eid in seen:
            reason = "Duplicate entry"
        else:
            citations = [v for _, v in walk(candidate) if isinstance(v, dict)
                         and "asset_id" in v and "pointer" in v and "quote" in v]
            if not citations or any(not scan.verify_citation(c) for c in citations):
                reason = "Citation missing, nonexistent or quote differs from saved scan"
            else:
                baseline = expected[eid]
                for key, value in candidate.items():
                    if key == "user_words":
                        if not isinstance(value, list) or any(w not in baseline[key] for w in value):
                            reason = "User wording not supported by an exact binding/caption/synonym"
                            break
                    elif key not in baseline or value != baseline[key]:
                        reason = "Unsupported content or altered binding: " + key
                        break
                if set(candidate) != set(baseline):
                    reason = "Missing or extra entry fields"
        if reason:
            rejected.append({"id": eid, "reason": reason})
        else:
            kept.append(candidate)
            seen.add(eid)
    return kept, rejected


def resolve_hint(entries: list[dict], label: str, *, report: str, page: str) -> list[dict]:
    """Prototype inspection only. Values after ':' are ignored and never stored."""
    word = plain(label.split(":", 1)[0]).casefold()
    matches = []
    for entry in entries:
        if entry["kind"] != "SemanticColumn":
            continue
        words = [w for w in entry["user_words"] if plain(w["word"]).casefold() == word
                 and w["context"].get("report") == report
                 and w["context"].get("page") == page]
        if words:
            matches.append({"id": entry["id"], "technical_name": entry["technical_name"], "support": words})
    return matches


def mapping_checks(entries: list[dict], limit: int = 5) -> list[dict]:
    checks, seen = [], set()
    candidates = []
    for entry in entries:
        if entry["kind"] != "SemanticColumn":
            continue
        for alias in entry["user_words"]:
            if alias["source"] not in {"slicer title", "visual field caption"}:
                continue
            ctx = alias["context"]
            key = (ctx["report_id"], ctx["page_id"], alias["word"])
            candidates.append((entry, alias, key))
    # Prefer five different columns, then fill from other page-scoped mappings.
    # This avoids reporting five appearances of one field as broad coverage.
    candidates.sort(key=lambda item: item[1]["source"] != "slicer title")
    used_fields = set()
    ordered = []
    rest = []
    for item in candidates:
        if item[0]["id"] in used_fields:
            rest.append(item)
        else:
            used_fields.add(item[0]["id"])
            ordered.append(item)
    for entry, alias, key in ordered + rest:
        ctx = alias["context"]
        if key in seen:
            continue
        seen.add(key)
        results = resolve_hint(entries, alias["word"], report=ctx["report"], page=ctx["page"])
        checks.append({"report": ctx["report"], "page": ctx["page"], "caption": alias["word"],
                       "expected": entry["technical_name"],
                       "status": "PASS" if len(results) == 1 and results[0]["id"] == entry["id"] else "FAIL",
                       "citations": alias["citations"]})
        if len(checks) == limit:
            return checks
    return checks


def build(document: Any, estate: str) -> dict:
    scan = Scan(document)
    candidates = draft(scan)
    kept, rejected = validate(scan, candidates)
    return {"schema": VERSION, "rules_version": RULES_VERSION, "estate": estate,
            "scan_fingerprint": scan.fingerprint, "use": dict(USE),
            "draft_method": "AI-authored extractive templates; no external AI/provider calls",
            "spend_usd": 0, "entries": kept, "rejected": rejected,
            "scan_gaps": scan.issues, "mapping_checks": mapping_checks(kept)}


def write_version(document: Any, estate: str, root: Path) -> tuple[dict, bool]:
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", estate):
        raise ValueError("Estate label must be a safe directory name")
    fingerprint = digest(document)
    folder = root / estate / fingerprint
    path = folder / "glossary.v1.json"
    if path.exists():
        saved = json.loads(path.read_text(encoding="utf-8"))
        # Never trust a corrupted cache or silently rewrite an immutable version.
        if (saved.get("scan_fingerprint") != fingerprint or saved.get("rules_version") != RULES_VERSION
                or hashlib.sha256(path.read_bytes()).hexdigest() != (folder / "integrity.sha256").read_text()):
            raise ValueError("Cached version differs: preserve it and review explicitly")
        return saved, False
    result = build(document, estate)
    folder.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    (folder / "integrity.sha256").write_text(hashlib.sha256(path.read_bytes()).hexdigest())
    (root / estate / "latest.json").write_text(json.dumps({"schema": VERSION,
        "scan_fingerprint": fingerprint, "path": str(path.relative_to(root / estate)).replace("\\", "/")}, indent=2))
    return result, True


def render(glossaries: list[dict]) -> str:
    """Standalone HTML; no fetch, external assets, writable controls or raw scan."""
    h = lambda value: html.escape(str(value), quote=True)
    sections, options = [], []
    for i, glossary in enumerate(glossaries):
        label = glossary["estate"]
        options.append(f'<option value="estate-{i}">{h(label)}</option>')
        rows = []
        for entry in glossary["entries"]:
            words = "".join('<li>' + h(w["word"]) + ' <small>' + h(w["source"] + " / " +
                w["context"].get("report", "") + " / " + w["context"].get("page", "")) + '</small></li>'
                for w in entry["user_words"])
            citations = {json.dumps(c, sort_keys=True) for c in entry["citations"]}
            for word in entry["user_words"]:
                citations.update(json.dumps(c, sort_keys=True) for c in word["citations"])
            refs = "".join('<li><code>' + h(c["asset_id"]) + '#' + h(c["pointer"]) +
                           '</code><br>' + h(json.dumps(c["quote"], ensure_ascii=False)) + '</li>'
                           for c in (json.loads(t) for t in sorted(citations)))
            definition = ('<details><summary>Saved calculation</summary><pre>' + h(entry["definition"]) +
                          '</pre></details>') if entry["definition"] else ''
            rows.append('<tr data-status="cited" hidden><td><b>' + h(entry["plain_name"]) + '</b><small>' + h(entry["kind"]) +
                        '</small></td><td>' + h(entry["meaning"]) + definition + '</td><td><ul>' + words +
                        '</ul></td><td><code>' + h(entry["technical_name"]) +
                        '</code></td><td><details><summary>Scan citations</summary><ul>' + refs +
                        '</ul></details></td><td><span class="status">AI-drafted</span></td></tr>')
        checks = ''.join('<li>' + h(c["status"] + ': ' + c["page"] + ' / ' + c["caption"] +
                                   ' → ' + c["expected"]) + '</li>' for c in glossary["mapping_checks"])
        inference_rows = []
        for entry in glossary.get("inferred_entries", []):
            ctx = entry["context"]
            refs = ''.join('<li><code>' + h(c['asset_id']) + '#' + h(c['pointer']) +
                           '</code><br>' + h(json.dumps(c['quote'], ensure_ascii=False)) + '</li>'
                           for c in entry['citations'])
            inference_rows.append('<tr data-status="inferred" hidden><td><b>' + h(entry['word']) + '</b></td><td><code>' +
                h(entry['technical_name']) + '</code></td><td>' +
                h(ctx['report'] + ' / ' + ctx['page'] + ' / ' + ctx['visual'] + ' / ' + ctx['measure']) +
                '</td><td>' + h(entry['reason']) + '</td><td><details><summary>Context citations, not proof of synonym</summary><ul>' +
                refs + '</ul></details></td><td><span class="inferred">inferred, needs confirmation</span></td></tr>')
        inferred_table = ('<h3>Inferred suggestions — separate from cited entries</h3><p>Not included in the cited checks. '
            'No recreate query has been run. A later live implementation must reproduce the user’s number before using a suggestion.</p>' +
            '<div class="scroll"><table><thead><tr><th>User word</th><th>Proposed column</th><th>Context: report / page / visual / measure</th>' +
            '<th>Why suggested</th><th>Context citations</th><th>Status</th></tr></thead><tbody>' +
            ''.join(inference_rows) + '</tbody></table></div>') if inference_rows else '<p>No inferred suggestions for this estate.</p>'
        sections.append(f'<section id="estate-{i}" hidden><h2>{h(label)}</h2><p>' +
            f'{len(rows)} kept · {len(glossary["rejected"])} rejected · {len(glossary["scan_gaps"])} scan gaps · AI spend $0.00</p>' +
            '<p class="fingerprint">Scan SHA-256: ' + h(glossary["scan_fingerprint"]) + '</p>' +
            '<details><summary>Five mapping checks</summary><ul>' + checks + '</ul></details>' +
            '<p class="count"></p>' + inferred_table + '<h3>Cited entries</h3><div class="scroll"><table><thead><tr><th>Plain name</th><th>Meaning</th>' +
            '<th>User words and where they appear</th><th>Technical name</th><th>Citation</th><th>Status</th>' +
            '</tr></thead><tbody>' + ''.join(rows) + '</tbody></table></div></section>')
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; connect-src 'none'; img-src 'none'; form-action 'none'; base-uri 'none'">
<title>Estate glossary prototype</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f6fb;color:#17243b;font:15px/1.5 system-ui,sans-serif}
header{background:#182847;color:white;padding:28px 4vw}h1{margin:0 0 8px}header p{margin:0;max-width:1000px}
main{padding:24px 4vw}.controls{display:flex;gap:18px;flex-wrap:wrap;margin-bottom:18px}
label{display:flex;gap:9px;align-items:center}select,input{font:inherit;padding:10px;border:1px solid #bdc8d9;border-radius:5px}
input{width:320px;max-width:85vw}section{background:white;padding:18px;border:1px solid #dce2ee;border-radius:9px;margin-bottom:24px}
section[hidden],tr[hidden]{display:none}h2{margin:0}table{width:100%;border-collapse:collapse}th{text-align:left;background:#edf1fa}
td,th{vertical-align:top;border-bottom:1px solid #e0e5ef;padding:12px}td:nth-child(1){min-width:150px}td:nth-child(2){min-width:200px}
td:nth-child(3){min-width:250px}td:nth-child(5){max-width:350px}small{display:block;color:#5b6880}ul{padding-left:17px;margin:0}
code,pre,.fingerprint{overflow-wrap:anywhere;white-space:pre-wrap;font-size:12px}pre{max-height:200px;overflow:auto}
summary{cursor:pointer;color:#3a4393}.status{display:inline-block;border-radius:12px;background:#ece8fa;color:#563a8c;padding:3px 9px;white-space:nowrap}
.scroll{overflow:auto}.warning{background:#fff0ca;padding:12px;border-radius:6px}.count{color:#5b6880}
.inferred{display:inline-block;background:#fff0cb;color:#765017;border:1px solid #dabb76;padding:4px 8px;border-radius:6px}
</style></head><body><header><h1>Estate glossary</h1><p>Separate offline prototype · question hints and plain wording only · never evidence or a verdict</p></header>
<main><p class="warning">AI-drafted using conservative metadata templates. No provider calls. Missing wording stays missing; entries are not human-approved. This page cannot query an estate or change DIA.</p>
<div class="controls"><label>Estate <select id="estate"><option value="all">All estates</option>''' + ''.join(options) + '''</select></label>
<label>Status <select id="status"><option value="all">All statuses</option><option value="cited">Cited only</option><option value="inferred">Inferred only</option></select></label>
<label>Find <input id="search" type="search" placeholder="Name, caption, page or column"></label>
<button id="previous" type="button">Previous 40</button><button id="next" type="button">Next 40</button></div>''' + ''.join(sections) + '''
</main><script>
const estate=document.getElementById('estate'),search=document.getElementById('search'),statusFilter=document.getElementById('status');
const previous=document.getElementById('previous'),next=document.getElementById('next');let page=0;const pageSize=40;
function update(){const q=search.value.toLocaleLowerCase();let maxPages=1;document.querySelectorAll('section').forEach(s=>{
s.hidden=estate.value!=='all'&&estate.value!==s.id;let matched=0,visible=0;
s.querySelectorAll('tbody tr').forEach(r=>{const match=r.textContent.toLocaleLowerCase().includes(q)&&(statusFilter.value==='all'||r.dataset.status===statusFilter.value);
r.hidden=true;if(match){r.hidden=s.hidden||matched<page*pageSize||matched>=(page+1)*pageSize;matched++;if(!r.hidden)visible++}});
if(!s.hidden)maxPages=Math.max(maxPages,Math.ceil(matched/pageSize));
s.querySelector('.count').textContent=matched+' matching entries; '+visible+' shown on page '+(page+1);});
previous.disabled=page===0;next.disabled=page>=maxPages-1;}
function reset(){page=0;update();}estate.value='estate-0';
estate.addEventListener('change',reset);search.addEventListener('input',reset);statusFilter.addEventListener('change',reset);
previous.addEventListener('click',()=>{if(page>0){page--;update();}});next.addEventListener('click',()=>{page++;update();});update();
</script></body></html>'''


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--estate", action="append", required=True, metavar="LABEL=SAVED_SCAN.json")
    parser.add_argument("--inferences", action="append", default=[], metavar="LABEL=AI_DRAFTS.json")
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    glossaries, summary = [], []
    proposals = {}
    for spec in args.inferences:
        label, separator, source = spec.partition("=")
        if not separator or label in proposals:
            parser.error("Use one --inferences LABEL=AI_DRAFTS.json per estate")
        proposals[label] = json.loads(Path(source).read_text(encoding="utf-8-sig"))
    for proposal in proposals.values():
        spend = proposal.get("spend_usd")
        if not isinstance(spend, (int, float)) or not math.isfinite(spend) or spend < 0:
            parser.error("Each inference input needs a nonnegative finite spend_usd")
    if sum(p["spend_usd"] for p in proposals.values()) > 8:
        parser.error("Draft ledger exceeds the $8 total cap")
    for spec in args.estate:
        label, separator, source = spec.partition("=")
        if not separator:
            parser.error("Use LABEL=SAVED_SCAN.json")
        document = json.loads(Path(source).read_text(encoding="utf-8-sig"))
        result, changed = write_version(document, label, args.output)
        if label in proposals:
            from .inference import attach_inferences
            result = attach_inferences(document, result, proposals[label], args.output)
        glossaries.append(result)
        summary.append({"estate": label, "kept": len(result["entries"]),
                        "rejected": len(result["rejected"]), "scan_gaps": len(result["scan_gaps"]),
                        "inferred": len(result.get("inferred_entries", [])),
                        "inferred_rejected": len(result.get("inferred_rejected", [])),
                        "spend_usd": result.get("spend_usd", 0), "new_version": changed,
                        "mapping_checks": result["mapping_checks"]})
    args.output.mkdir(parents=True, exist_ok=True)
    (args.output / "index.html").write_text(render(glossaries), encoding="utf-8")
    (args.output / "build-report.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps([{k: v for k, v in s.items() if k != "mapping_checks"} for s in summary]))


if __name__ == "__main__":
    main()
