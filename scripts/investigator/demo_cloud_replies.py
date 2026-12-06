"""Execute-only adapter to the unchanged worker reply mailbox."""
import json
import re


def send(connect, key, text):
    if not isinstance(key, str) or not re.fullmatch('[0-9a-f]{64}', key):
        raise ValueError('DEMO_REPLY_BOUND')
    if not isinstance(text, str) or not 0 < len(text) <= 4000:
        raise ValueError('DEMO_REPLY_BOUND')
    from .planner_recording import _safe
    _safe(text.encode('utf8'))
    body = json.dumps({'question_key':key, 'text':text}, ensure_ascii=False,
                      sort_keys=True, separators=(',', ':'))
    connection = connect()
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT dia_web.send_worker_reply(%s,%s)', (key, body))
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
