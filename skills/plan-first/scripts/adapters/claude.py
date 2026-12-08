"""Claude Code native transport."""
import json
import uuid
from .base import ReviewResult


class ClaudeAdapter:
    efforts = frozenset(('low', 'medium', 'high', 'xhigh', 'max', 'ultracode'))

    def initial_session_id(self):
        return str(uuid.uuid4())

    def command(self, settings, session_id, new):
        cmd = [settings['executable'], '-p', '--permission-mode', 'plan',
               '--tools', 'Read,Glob,Grep', '--disallowedTools', 'mcp__*',
               '--strict-mcp-config', '--mcp-config', '{"mcpServers":{}}',
               '--output-format', 'json']
        if settings['model'] != 'default':
            cmd += ['--model', settings['model']]
        if settings['effort'] != 'default':
            cmd += ['--effort', settings['effort']]
        return cmd + (['--session-id', session_id] if new else ['--resume', session_id])

    def parse(self, raw):
        obj = json.loads(raw)
        if not isinstance(obj, dict):
            raise ValueError('Unexpected Claude result')
        usage = obj.get('modelUsage')
        models = sorted(usage) if isinstance(usage, dict) else []
        return ReviewResult(obj.get('session_id'), obj.get('result'),
                            obj.get('type') == 'result' and obj.get('subtype') == 'success'
                            and obj.get('is_error') is False, models)

    def recover_session_id(self, raw):
        # UUID is assigned before the first call; no guessing from partial output.
        return None
