"""Restore the recorded portal and deactivate only this channel's revisions."""
import argparse
import time
from provision_identity import request, BASE

REVISIONS = {'dia-demo-web--servicenow-13b92722be', 'dia-demo-web--servicenow-cost-1203',
             'dia-demo-web--report-routing-1203', 'dia-demo-web--admission-report-1203',
             'dia-demo-web--admission-report-1203b'}
ROLLBACK = 'dia-demo-web--portal-budget70'


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--processing-disabled', action='store_true')
    args = p.parse_args()
    if not args.processing_disabled:
        raise RuntimeError('Disable outbound and reconcile active incidents first')
    path = BASE + '/providers/Microsoft.App/containerApps/dia-demo-web'
    suffix = '?api-version=2024-03-01'
    app = request('GET', path + suffix)
    configuration = app['properties']['configuration']
    traffic = configuration['ingress']['traffic']
    live = [r['revisionName'] for r in traffic if r.get('weight')]
    if len(live) != 1 or live[0] not in REVISIONS | {ROLLBACK}:
        raise RuntimeError('Portal has advanced; review rollback rather than replacing it')
    preserved = [dict(r, weight=0) for r in traffic if r['revisionName'] not in REVISIONS | {ROLLBACK}]
    request('POST', path + '/revisions/' + ROLLBACK + '/activate' + suffix)
    configuration['ingress']['traffic'] = preserved + [{'revisionName': ROLLBACK, 'weight': 100}]
    request('PATCH', path + suffix, {'properties': {'configuration': configuration}})
    for attempt in range(20):
        after = request('GET', path + suffix)['properties']['configuration']['ingress']['traffic']
        if after == configuration['ingress']['traffic']:
            break
        time.sleep(2)
    else:
        raise RuntimeError('Traffic readback differs; no revision deactivated')
    for revision in sorted(REVISIONS):
        request('POST', path + '/revisions/' + revision + '/deactivate' + suffix)
    print('Recorded portal restored; only ServiceNow revisions deactivated; Teams label preserved.')


if __name__ == '__main__':
    main()
