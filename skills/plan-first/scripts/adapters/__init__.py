"""Explicit registry: configuration cannot load arbitrary modules or commands."""
from .claude import ClaudeAdapter
from .codex import CodexAdapter

ADAPTERS = {'claude': ClaudeAdapter(), 'codex': CodexAdapter()}


def get_adapter(name):
    if name not in ADAPTERS:
        raise ValueError(f'Unsupported reviewer adapter: {name}')
    return ADAPTERS[name]
