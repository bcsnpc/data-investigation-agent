"""Channel authentication only. No credentials enter an investigation payload."""
import hashlib
import hmac
import json
import re
import time

MAX_BODY = 32_768


def authenticated_body(body, timestamp, signature, secret, *, now=None):
    if not isinstance(body, bytes) or not 0 < len(body) <= MAX_BODY:
        raise ValueError('BODY_BOUND')
    if not isinstance(timestamp, str) or not re.fullmatch(r'[0-9]{10}', timestamp):
        raise PermissionError('WEBHOOK_AUTH')
    if abs((time.time() if now is None else now) - int(timestamp)) > 300:
        raise PermissionError('WEBHOOK_AUTH')
    if not isinstance(secret, bytes) or len(secret) < 32:
        raise ValueError('WEBHOOK_SECRET_REQUIRED')
    expected = hmac.new(secret, timestamp.encode() + b'\n' + body, hashlib.sha256).hexdigest()
    if not isinstance(signature, str) or not hmac.compare_digest(signature, expected):
        raise PermissionError('WEBHOOK_AUTH')
    def unique(pairs):
        value = {}
        for key, item in pairs:
            if key in value: raise ValueError('DUPLICATE_JSON_KEY')
            value[key] = item
        return value
    return json.loads(body, object_pairs_hook=unique)


def authenticate(body, timestamp, signature, secret, *, now=None):
    return validate(authenticated_body(body, timestamp, signature, secret, now=now))


def authenticate_tick(body, timestamp, signature, secret, *, now=None):
    value = authenticated_body(body, timestamp, signature, secret, now=now)
    if (not isinstance(value, dict) or set(value) != {'tick_id'} or
            not isinstance(value['tick_id'], str) or
            not re.fullmatch(r'[0-9a-f]{32}', value['tick_id'])):
        raise ValueError('TICK_INVALID')
    return value['tick_id']


def validate(value):
    required = {'event_id', 'kind', 'incident_id', 'number', 'caller_id', 'caller_name',
                'caller_email', 'actor_id', 'actor_username', 'assignment_group'}
    optional = {'short_description', 'description', 'category', 'attachments', 'text', 'original_group'}
    if not isinstance(value, dict) or not required <= value.keys() <= required | optional:
        raise ValueError('EVENT_FIELDS')
    for key, item in value.items():
        if key == 'attachments':
            if type(item) is not bool: raise ValueError('ATTACHMENT_FLAG')
        elif not isinstance(item, str) or len(item) > (6000 if key in ('description', 'text') else 300):
            raise ValueError('EVENT_FIELD_BOUND')
    for key in ('event_id', 'incident_id', 'caller_id', 'actor_id', 'assignment_group'):
        if not re.fullmatch(r'[0-9a-f]{32}', value[key]): raise ValueError('NATIVE_ID_REQUIRED')
    if value['kind'] not in ('new', 'reply'): raise ValueError('EVENT_KIND')
    if not value['caller_name'].strip() or not value['caller_email'].strip(): raise ValueError('CALLER_REQUIRED')
    return value
