"""Reuse portal display templates; never send captures to an AI provider."""
import json
from pathlib import Path
import subprocess


class Renderer:
    def call(self, method, *args):
        run = subprocess.run(['node', str(Path(__file__).with_name('render.cjs'))],
            input=json.dumps({'method': method, 'args': args}), text=True, encoding='utf8',
            capture_output=True, timeout=10)
        if run.returncode: raise ValueError('JOURNAL_RENDER_FAILED')
        return json.loads(run.stdout)

    def final(self, *args): return self.call('final', *args)
    def question(self, question): return self.call('question', question)
    def progress(self, event): return self.call('progress', event)
