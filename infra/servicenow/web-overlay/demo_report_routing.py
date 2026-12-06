"""Channel routing from installed report metadata; no investigation or AI calls."""
import hashlib
import re
import unicodedata


def words(value):
    return ' '.join(re.findall(r'[^\W_]+', unicodedata.normalize('NFKC', value).casefold()))


def resolve(text, catalogs, estates, selection=''):
    if not isinstance(text, str) or not 0 < len(text) <= 50000:
        raise ValueError('QUESTION_REQUIRED')
    rows = []
    for estate, assets in catalogs.items():
        if estate not in estates or estates[estate].get('mode', 'disabled') == 'disabled': continue
        for asset in assets:
            if asset.get('kind') != 'report' or not asset.get('name'): continue
            key = hashlib.sha256((estate + '\0' + asset['id']).encode()).hexdigest()
            rows.append({'id': key, 'name': asset['name'], 'estate_id': estate,
                         'detail': estates[estate].get('name', estate)})
    if selection:
        chosen = [r for r in rows if r['id'] == selection]
        if len(chosen) != 1: raise ValueError('REPORT_SELECTION_INVALID')
        return {'estate_id': chosen[0]['estate_id'], 'report': chosen[0]['name']}
    normalized = words(text)
    def matches(name):
        return bool(name and re.search(r'(?<!\w)' + re.escape(words(name)) + r'(?!\w)', normalized))
    exact = [r for r in rows if matches(r['name'])]
    if exact:
        # Prefer a full title over its prefix, but keep separately named reports.
        matched = [r for r in exact if not any(words(r['name']) != words(other['name'])
                   and words(r['name']) in words(other['name']) for other in exact)]
    else:
        matched = [r for r in rows if matches(re.sub(r'[_ ]?[0-9a-f]{6,8}$', '', r['name']))]
    found = {r['estate_id'] for r in matched}
    if len(found) == 1:
        # Same-estate report ambiguity remains with the existing target checks.
        return {'estate_id': next(iter(found))}
    return {'question': 'Which report are you looking at? Choose its name, or reply with the report name.',
            'choices': matched or rows}
