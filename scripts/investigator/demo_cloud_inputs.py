"""Hash-checked ticket descriptor materialization before the unchanged runner.

The immutable deployment blueprint is separate from the create-only ticket blob.
No caller can provide a query, catalog, model specification or executable code.
"""
import base64
from copy import deepcopy
import hashlib
import json
from pathlib import Path


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf8')


def ticket_files(descriptor, blueprint):
    expected='sha256:'+hashlib.sha256(canonical(blueprint)).hexdigest()
    if set(descriptor)-{'text','screenshot','config_reference'} or descriptor.get('config_reference')!=expected:
        raise ValueError('TICKET_CONFIG_REFERENCE_DIFFERS')
    if not isinstance(descriptor.get('text'),str) or not 0<len(descriptor['text'])<=150000:
        raise ValueError('TICKET_TEXT_BOUND')
    ticket={'text':descriptor['text']}
    # A pre-existing qualified intake is part of the immutable configuration,
    # never supplied by the browser or selected for a different question.
    if blueprint.get('qualified_text')==descriptor['text'] and blueprint.get('saved_intake'):
        ticket={'intake':deepcopy(blueprint['saved_intake'])}
    spec=deepcopy(blueprint['spec']);files={}
    if descriptor.get('screenshot'):
        raw=base64.b64decode(descriptor['screenshot'],validate=True)
        if len(raw)>9000000 or not raw.startswith((b'\x89PNG\r\n\x1a\n',b'\xff\xd8\xff')):
            raise ValueError('TICKET_SCREENSHOT_BOUND_OR_FORMAT')
        sha=hashlib.sha256(raw).hexdigest()
        files['screenshot.png']=raw
        spec['screenshots']={sha:{'path':'/inputs/screenshot.png','sha256':sha}}
        (ticket.get('intake') or ticket)['screenshot']={'sha256':sha,'field_names':[]}
    files['demo-ticket.json']=canonical(ticket)
    spec['ticket']={'path':'/inputs/demo-ticket.json','sha256':hashlib.sha256(files['demo-ticket.json']).hexdigest()}
    files['demo-spec.json']=canonical(spec)
    return files


def materialize(descriptor_raw, blueprint, *, descriptor_sha256, download, extract, root):
    if hashlib.sha256(descriptor_raw).hexdigest()!=descriptor_sha256:
        raise ValueError('TICKET_DESCRIPTOR_HASH_DIFFERS')
    files=ticket_files(json.loads(descriptor_raw),blueprint)
    archive=blueprint['archive']
    raw=download(archive['url'],archive['compressed_limit'])
    if len(raw)>archive['compressed_limit']: raise ValueError('STATIC_ARCHIVE_BOUND')
    root=Path(root)
    extract(raw,root,expected=archive['sha256'],expanded_limit=archive['expanded_limit'])
    # Existing extractor marks files read-only. Only the ticket and its derived
    # spec are replaced; native definitions remain byte-for-byte unchanged.
    root.chmod(0o755)
    for name,body in files.items():
        target=root/name
        if target.exists():target.chmod(0o644)
        target.write_bytes(body);target.chmod(0o444)
    root.chmod(0o555)
    return {name:hashlib.sha256(body).hexdigest() for name,body in files.items()}
