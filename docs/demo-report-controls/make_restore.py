"""Prepare an original report definition for owner rollback; no network calls."""
import base64
import json
import sys
from pathlib import Path
root = Path(__file__).resolve().parent / "before"
report = sys.argv[1]
if report not in {"692f3ead-d1d1-4f7f-984b-51e54f3e7497", "2bc1cb2d-9230-4b8f-b7dc-c9f6b2151995"}:
    raise SystemExit("Unknown report")
source = root / report
parts = [{"path": p.relative_to(source).as_posix(), "payload": base64.b64encode(p.read_bytes()).decode(), "payloadType": "InlineBase64"} for p in sorted(source.rglob("*")) if p.is_file()]
Path(sys.argv[2]).write_text(json.dumps({"definition": {"parts": parts}}), encoding="utf-8")
