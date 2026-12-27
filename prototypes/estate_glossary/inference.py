"""Validate context for AI hypotheses, WITHOUT certifying the proposed synonym.

These are a separate artifact and never fed into the cited resolver or checks.
No model provider is called here. Drafts can be authored by an assistant from a
local metadata-only context pack. No data values are necessary.
"""
import json
import math
from pathlib import Path

from .builder import Scan, USE, digest, draft, visual_title

STATUS = "inferred, needs confirmation"
LATER_RULE = ("Not implemented: use an inferred mapping only if a recreate step with the same "
              "scope reproduces the user's number. Otherwise ask in the report's own words. "
              "A matching number is a prerequisite, not evidence for a verdict or permission to query.")


def validate_inferences(document: dict, proposals: dict) -> tuple[list[dict], list[dict]]:
    scan = Scan(document)
    cited = {e['id']: e for e in draft(scan)}
    kept, rejected = [], []
    if proposals.get('scan_fingerprint') != scan.fingerprint:
        return [], [{'reason': 'AI drafts refer to a different scan fingerprint'}]
    if proposals.get('drafting_mode') != 'assistant_metadata_only':
        return [], [{'reason': 'Expected an explicitly metadata-only assistant draft'}]
    spent = proposals.get('spend_usd')
    if not isinstance(spent, (int, float)) or not math.isfinite(spent) or not 0 <= spent <= 8:
        return [], [{'reason': 'Invalid draft spend ledger'}]
    seen = set()
    for proposal in proposals.get('entries', []):
        try:
            if set(proposal) != {'word', 'target_id', 'page_id', 'visual_id', 'measure_id', 'reason'}:
                raise ValueError('Unexpected or missing draft fields')
            word, reason = proposal['word'], proposal['reason']
            if not isinstance(word, str) or not word.strip() or len(word) > 100:
                raise ValueError('Expected a short user word, not ticket text or a filter value')
            if not isinstance(reason, str) or not reason.strip() or len(reason) > 1000:
                raise ValueError('Expected a short inference rationale')
            target = scan.assets[proposal['target_id']]
            page = scan.assets[proposal['page_id']]
            visual = scan.assets[proposal['visual_id']]
            measure = scan.assets[proposal['measure_id']]
            if (target.get('kind') != 'SemanticColumn' or page.get('kind') != 'ReportPage'
                    or visual.get('kind') != 'ReportVisual' or measure.get('kind') != 'Measure'):
                raise ValueError('Wrong scan item kinds in inference context')
            if visual.get('parent_id') != page['id']:
                raise ValueError('Visual is not on the cited page')
            bindings = {b['id'] for b in cited[visual['id']].get('bound_fields', [])}
            if target['id'] not in bindings or measure['id'] not in bindings:
                raise ValueError('Both proposed column and cited measure must be bound in the cited visual')
            ctx = scan.context(visual)
            existing = cited[target['id']]['user_words']
            if any(w['word'].casefold() == word.strip().casefold() and w['context'].get('page_id') == page['id']
                   for w in existing):
                raise ValueError('Word already has a cited binding on this page; keep it in the cited group')
            identity = (word.casefold(), target['id'], page['id'], visual['id'], measure['id'])
            if identity in seen:
                raise ValueError('Duplicate inference')
            seen.add(identity)
            title = visual_title(visual)
            ctx.update(visual=title[0] if title else visual['name'], measure=measure['name'])
            citations = [scan.citation(page, '/name'), scan.citation(visual, '/name'),
                         scan.citation(measure, '/name'), scan.citation(target, '/name')]
            if title:
                citations.append(scan.citation(visual, title[1]))
            for binding in cited[visual['id']]['bound_fields']:
                if binding['id'] in {target['id'], measure['id']}:
                    citations.extend(binding['citations'])
            meta = measure.get('metadata', {})
            for key in ('expression', 'description'):
                if isinstance(meta.get(key), (str, list)):
                    citations.append(scan.citation(measure, '/metadata/' + key))
            kept.append({'word': word.strip(), 'target_id': target['id'],
                         'technical_name': cited[target['id']]['technical_name'],
                         'reason': reason.strip(), 'context': ctx, 'citations': citations,
                         'status': STATUS, 'use': dict(USE), 'counts_as_cited_pass': False,
                         'recreate_status': 'not run; no estate queries', 'future_use_rule': LATER_RULE})
        except (KeyError, TypeError, ValueError) as error:
            rejected.append({'word': proposal.get('word', '') if isinstance(proposal, dict) else '',
                             'reason': str(error)})
    return kept, rejected


def attach_inferences(document: dict, glossary: dict, proposals: dict, root: Path) -> dict:
    kept, rejected = validate_inferences(document, proposals)
    result = dict(glossary)
    # Preserve glossary.v1.json unchanged: hypotheses version independently.
    artifact = {'schema': 'estate-glossary-inferences-v1', 'estate': glossary['estate'],
                'scan_fingerprint': glossary['scan_fingerprint'],
                'draft_fingerprint': digest(proposals), 'status': STATUS,
                'drafting_mode': proposals.get('drafting_mode'),
                'spend_usd': proposals.get('spend_usd', 0),
                'entries': kept, 'rejected': rejected, 'future_use_rule': LATER_RULE}
    folder = root / glossary['estate'] / glossary['scan_fingerprint'] / 'inferences'
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / (digest(proposals) + '.json')
    encoded = json.dumps(artifact, ensure_ascii=False, indent=2)
    if path.exists() and path.read_text(encoding='utf-8') != encoded:
        raise ValueError('Immutable inference artifact differs; preserve and review')
    path.write_text(encoded, encoding='utf-8')
    result.update(inferred_entries=kept, inferred_rejected=rejected,
                  spend_usd=artifact['spend_usd'], inference_fingerprint=digest(proposals))
    return result
