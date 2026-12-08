"""Codex native JSONL transport."""
import json
from .base import ReviewResult


class CodexAdapter:
    efforts = frozenset(('none', 'minimal', 'low', 'medium', 'high', 'xhigh', 'max', 'ultra'))

    def initial_session_id(self):
        return None

    def command(self, settings, session_id, new):
        cmd = [settings['executable'], '--ask-for-approval', 'never', 'exec',
               '--sandbox', 'read-only', '--json']
        if settings['model'] != 'default':
            cmd += ['--model', settings['model']]
        if settings['effort'] != 'default':
            cmd += ['-c', 'model_reasoning_effort=' + json.dumps(settings['effort'])]
        return cmd + (['-'] if new else ['resume', session_id, '-'])

    def parse(self, raw):
        sid, result, complete, failed = None, None, False, False
        for line in raw.splitlines():
            if not line.strip():
                continue
            event = json.loads(line)
            if event.get('type') == 'thread.started':
                candidate = event.get('thread_id')
                if sid and sid != candidate:
                    raise ValueError('Multiple Codex session IDs returned')
                sid = candidate
            elif event.get('type') == 'item.completed':
                item = event.get('item', {})
                if item.get('type') == 'agent_message':
                    result = item.get('text')
            elif event.get('type') == 'turn.completed':
                complete = True
            elif event.get('type') == 'turn.failed':
                failed = True
        # JSONL contract does not promise a resolved model identifier.
        return ReviewResult(sid, result, complete and not failed)

    def recover_session_id(self, raw):
        ids = set()
        for line in raw.splitlines():
            try:
                obj = json.loads(line)
                if obj.get('type') == 'thread.started':
                    ids.add(obj['thread_id'])
            except (ValueError, AttributeError, KeyError, TypeError):
                continue
        return ids.pop() if len(ids) == 1 else None
