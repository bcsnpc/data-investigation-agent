"""Synthetic metadata only. No production imports, estate queries or model calls."""
import copy
import json
import socket
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from prototypes.estate_glossary.builder import (
    Scan, build, draft, main, mapping_checks, render, resolve_hint, validate, write_version,
)


def fixture():
    assets = [
        {"id": "model/one", "kind": "SemanticModel", "name": "Example model", "metadata": {"id": "one"}},
        {"id": "model/t", "kind": "SemanticTable", "name": "people", "parent_id": "model/one", "metadata": {}},
        {"id": "model/t/name", "kind": "SemanticColumn", "name": "person_name", "parent_id": "model/t",
         "metadata": {"description": "Name of the person.", "synonyms": ["Person"]}},
        {"id": "model/t/amount", "kind": "SemanticColumn", "name": "amount", "parent_id": "model/t", "metadata": {}},
        {"id": "model/t/total", "kind": "Measure", "name": "Total", "parent_id": "model/t",
         "metadata": {"expression": "SUM(people[amount])"}},
        {"id": "report/one", "kind": "Report", "name": "Example report", "metadata": {"datasetId": "one"}},
        {"id": "page/a", "kind": "ReportPage", "name": "First", "parent_id": "report/one", "metadata": {}},
        {"id": "page/b", "kind": "ReportPage", "name": "Second", "parent_id": "report/one", "metadata": {}},
        {"id": "sql/view", "kind": "SqlObject", "name": "dbo.current_people", "metadata": {
            "type_desc": "VIEW", "columns": [{"name": "person_name", "data_type": "nvarchar"}]}},
    ]
    for page, title in [("a", "Operator"), ("b", "Reviewer")]:
        assets.append({"id": "visual/" + page, "kind": "ReportVisual", "name": "selector",
            "parent_id": "page/" + page, "metadata": {"visual": {
                "visualType": "slicer", "visualContainerObjects": {"title": [{"properties": {
                    "show": {"expr": {"Literal": {"Value": "true"}}},
                    "text": {"expr": {"Literal": {"Value": "'" + title + "'"}}}}}]},
                "query": {"queryState": {"Values": {"projections": [{
                    "displayName": "Person name", "field": {"Column": {
                        "Expression": {"SourceRef": {"Entity": "people"}}, "Property": "person_name"}}}]}}}}}})
    return {"assets": assets}


class GlossaryTests(unittest.TestCase):
    def setUp(self):
        self.doc = fixture()
        self.result = build(self.doc, "example")
        self.entries = self.result["entries"]

    def test_caption_binds_exact_column_and_has_citation_chain(self):
        hits = resolve_hint(self.entries, "Operator: private example value", report="Example report", page="First")
        self.assertEqual([h["technical_name"] for h in hits], ["people.person_name"])
        support = hits[0]["support"][0]
        self.assertEqual(support["source"], "slicer title")
        self.assertTrue(all(Scan(self.doc).verify_citation(c) for c in support["citations"]))
        self.assertNotIn("private example value", json.dumps(self.result))

    def test_same_column_keeps_different_captions_scoped_to_pages(self):
        self.assertTrue(resolve_hint(self.entries, "Reviewer", report="Example report", page="Second"))
        self.assertFalse(resolve_hint(self.entries, "Reviewer", report="Example report", page="First"))
        self.assertFalse(resolve_hint(self.entries, "Operator", report="Other report", page="First"))

    def test_measure_meaning_comes_from_its_definition(self):
        entry = next(e for e in self.entries if e["id"] == "model/t/total")
        self.assertEqual(entry["meaning"], "Sum of amount.")
        self.assertEqual(entry["definition"], "SUM(people[amount])")
        self.assertIn("/metadata/expression", [c["pointer"] for c in entry["citations"]])

    def test_fake_citation_is_rejected(self):
        candidate = copy.deepcopy(self.entries[0])
        candidate["citations"][0]["asset_id"] = "fake/item"
        kept, rejected = validate(Scan(self.doc), [candidate])
        self.assertFalse(kept)
        self.assertIn("Citation", rejected[0]["reason"])

    def test_existing_but_unrelated_citation_does_not_support_alias(self):
        candidate = copy.deepcopy(next(e for e in self.entries if e["id"] == "model/t/amount"))
        candidate["user_words"].append({"word": "Operator", "source": "slicer title",
            "context": {}, "citations": [Scan(self.doc).citation(self.doc["assets"][0], "/name")]})
        kept, rejected = validate(Scan(self.doc), [candidate])
        self.assertFalse(kept)
        self.assertIn("not supported", rejected[0]["reason"])

    def test_rejects_wrong_binding_even_when_caption_quote_exists(self):
        source = next(e for e in self.entries if e["id"] == "model/t/name")
        target = copy.deepcopy(next(e for e in self.entries if e["id"] == "model/t/amount"))
        target["user_words"].append(next(w for w in source["user_words"] if w["word"] == "Operator"))
        kept, _ = validate(Scan(self.doc), [target])
        self.assertFalse(kept)

    def test_fabricated_meaning_and_forged_approval_are_rejected(self):
        for key, value in [("meaning", "This proves a business defect."),
                           ("status", "approved"), ("use", {"evidence": True})]:
            candidate = copy.deepcopy(self.entries[0]); candidate[key] = value
            self.assertFalse(validate(Scan(self.doc), [candidate])[0])

    def test_view_and_its_column_are_covered_without_a_report(self):
        view = next(e for e in self.entries if e["id"] == "sql/view")
        self.assertIn("View", view["meaning"])
        col = next(e for e in self.entries if e["id"] == "sql/view#column/person_name")
        self.assertEqual(col["technical_name"], "dbo.current_people.person_name")
        self.assertEqual(col["citations"][0]["pointer"], "/metadata/columns/0/name")

    def test_explicit_column_does_not_duplicate_embedded_column(self):
        doc = copy.deepcopy(self.doc)
        doc["assets"].append({"id": "sql/col", "kind": "SqlColumn", "name": "person_name",
                              "parent_id": "sql/view", "metadata": {}})
        entries = build(doc, "example")["entries"]
        self.assertEqual(sum(e["technical_name"] == "dbo.current_people.person_name" for e in entries), 1)

    def test_unknown_model_not_resolved_by_loose_column_name(self):
        doc = copy.deepcopy(self.doc)
        next(x for x in doc["assets"] if x["id"] == "report/one")["metadata"]["datasetId"] = "missing"
        result = build(doc, "example")
        self.assertTrue(result["scan_gaps"])
        self.assertFalse(resolve_hint(result["entries"], "Operator", report="Example report", page="First"))

    def test_ambiguous_column_label_is_not_selected(self):
        doc = copy.deepcopy(self.doc)
        doc["assets"].append({"id": "model/t/second", "kind": "SemanticColumn", "name": "other_name",
                              "parent_id": "model/t", "metadata": {}})
        visual = copy.deepcopy(next(x for x in doc["assets"] if x["id"] == "visual/a"))
        visual["id"] = "visual/other"
        visual["metadata"]["visual"]["query"]["queryState"]["Values"]["projections"][0]["field"]["Column"]["Property"] = "other_name"
        doc["assets"].append(visual)
        entries = build(doc, "example")["entries"]
        self.assertEqual(len(resolve_hint(entries, "Operator", report="Example report", page="First")), 2)
        self.assertTrue(any(c["status"] == "FAIL" for c in mapping_checks(entries)))

    def test_hidden_title_is_not_claimed_as_on_screen_caption(self):
        doc = copy.deepcopy(self.doc)
        visual = next(x for x in doc["assets"] if x["id"] == "visual/a")
        visual["metadata"]["visual"]["visualContainerObjects"]["title"][0]["properties"]["show"]["expr"]["Literal"]["Value"] = "false"
        result = build(doc, "example")
        self.assertFalse(resolve_hint(result["entries"], "Operator", report="Example report", page="First"))

    def test_multi_column_slicer_title_is_not_attached_to_one_column(self):
        doc = copy.deepcopy(self.doc)
        visual = next(x for x in doc["assets"] if x["id"] == "visual/a")
        projections = visual["metadata"]["visual"]["query"]["queryState"]["Values"]["projections"]
        extra = copy.deepcopy(projections[0]);extra["field"]["Column"]["Property"] = "amount"
        projections.append(extra)
        self.assertFalse(resolve_hint(build(doc, "example")["entries"], "Operator", report="Example report", page="First"))

    def test_fingerprint_rebuild_only_when_scan_changes(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            first, changed = write_version(self.doc, "example", root)
            self.assertTrue(changed)
            second, changed = write_version(self.doc, "example", root)
            self.assertFalse(changed)
            self.assertEqual(first, second)
            doc = copy.deepcopy(self.doc);doc["assets"][0]["metadata"]["description"] = "Changed scan"
            third, changed = write_version(doc, "example", root)
            self.assertTrue(changed)
            self.assertNotEqual(first["scan_fingerprint"], third["scan_fingerprint"])
            self.assertEqual(len(list((root / "example").glob("*/glossary.v1.json"))), 2)

    def test_unchanged_scan_does_not_draft_again(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            write_version(self.doc, 'example', root)
            with patch('prototypes.estate_glossary.builder.build', side_effect=AssertionError('No redraft')):
                _, changed = write_version(self.doc, 'example', root)
            self.assertFalse(changed)

    def test_corrupted_cached_version_fails_without_overwriting(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            result, _ = write_version(self.doc, 'example', root)
            path = root / 'example' / result['scan_fingerprint'] / 'glossary.v1.json'
            changed = json.loads(path.read_text());changed['entries'][0]['meaning'] = 'Tampered'
            path.write_text(json.dumps(changed))
            with self.assertRaisesRegex(ValueError, 'Cached version differs'):
                write_version(self.doc, 'example', root)

    def test_no_network_and_no_rows_or_credentials_in_export(self):
        doc = copy.deepcopy(self.doc)
        doc["assets"][0]["metadata"].update(rows=[{"name": "PRIVATE_ROW_MARKER"}],
            password="PRIVATE_PASSWORD_MARKER", accessToken="PRIVATE_TOKEN_MARKER")
        with patch.object(socket, "create_connection", side_effect=AssertionError("Network forbidden")):
            result = build(doc, "example")
        encoded = json.dumps(result) + render([result])
        self.assertNotIn("PRIVATE_ROW_MARKER", encoded)
        self.assertNotIn("PRIVATE_PASSWORD_MARKER", encoded)
        self.assertNotIn("PRIVATE_TOKEN_MARKER", encoded)
        self.assertEqual(result["spend_usd"], 0)

    def test_html_escapes_scan_text_and_has_no_external_requests(self):
        result = copy.deepcopy(self.result)
        result["entries"][0]["plain_name"] = '<img src=x onerror="alert(1)">'
        page = render([result])
        self.assertNotIn('<img src=x', page)
        self.assertIn('&lt;img', page)
        self.assertIn("connect-src 'none'", page)
        self.assertNotIn("fetch(", page)

    def test_cli_writes_offline_html_and_versioned_json(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder);source = root / "scan.json"
            source.write_text(json.dumps(self.doc))
            main(["--estate", "example=" + str(source), "--output", str(root / "out")])
            self.assertTrue((root / "out" / "index.html").exists())
            self.assertTrue((root / "out" / "example" / "latest.json").exists())


if __name__ == "__main__":
    unittest.main()
