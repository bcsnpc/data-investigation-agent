"""Offline deterministic delivery replay; never calls a provider or estate."""
import hashlib
import json
from pathlib import Path
from test_saved_target_delivery import FIXTURE, replay


def main():
    raw = FIXTURE.read_bytes()
    saved = json.loads(raw)
    rows = []
    for channel, item in saved.items():
        drafts = item['drafts'] if channel == 'portal' else item['drafts'][-1:]
        for index, draft in enumerate(drafts, 1):
            value, resolution, conclusion, answer = replay(item, draft)
            assert value['cause'] == draft['cause']
            assert value['direct_answer'] == draft['direct_answer']
            rows.append({'channel': channel, 'draft': index,
                         'saved_final_verdict': item['saved_verdict'],
                         'deterministic_validation': 'PASS',
                         'draft_verdict': conclusion['verdict_class'],
                         'resolution': resolution['reason'],
                         'reused_cited_read': 'basis' in resolution,
                         'cause_unchanged': True, 'direct_answer_unchanged': True,
                         'business_sha256': hashlib.sha256(answer['business'].encode()).hexdigest()})
    report = {'fixture_sha256': hashlib.sha256(raw).hexdigest(), 'estate_reads': 0,
              'model_calls': 0, 'cost_usd': 0, 'drafts': rows,
              'limitation': 'Replays saved drafts through deterministic reference, scope, target, conclusion and grounded-answer checks. No new evaluator decision or live outcome is claimed. The saved portal evaluator reviewed the later fallback, not these causal drafts.'}
    Path('docs/saved-delivery-replay.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__': main()
