"""Strict, optional user settings. No shell commands, imports or credentials."""
import json
import os
from pathlib import Path
import re
import shutil
from adapters import ADAPTERS, get_adapter

DEFAULT = {'reviewer': {'adapter': 'auto', 'model': 'default', 'effort': 'default'},
           'maxRounds': 3, 'timeoutSeconds': 600}
ALIASES = {'auto', 'same-as-planner'}
MODEL_TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.:/@+-]{0,199}\Z')
EFFORT_TOKEN = re.compile(r'[A-Za-z0-9][A-Za-z0-9_+-]{0,39}\Z')


def model_id(value):
    if not isinstance(value, str) or not MODEL_TOKEN.fullmatch(value):
        raise ValueError('Invalid model identifier (use a native CLI model ID or alias)')
    return value


def exact_model_id(value):
    value = model_id(value)
    if value in {'default', 'same-as-planner', 'auto', 'opus', 'sonnet', 'haiku', 'best', 'latest'}:
        raise ValueError('Same-model review needs the actual planner model ID, not an alias/default')
    return value


def effort_id(value):
    if not isinstance(value, str) or not EFFORT_TOKEN.fullmatch(value):
        raise ValueError('Invalid reasoning effort label')
    return value


def read_config(path):
    data = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(data, dict) or set(data) - set(DEFAULT):
        raise ValueError(f'Unknown or invalid config keys: {path}')
    if 'reviewer' in data:
        r = data['reviewer']
        if not isinstance(r, dict) or set(r) - set(DEFAULT['reviewer']):
            raise ValueError(f'Unknown or invalid reviewer keys: {path}')
        if 'adapter' in r and (not isinstance(r['adapter'], str) or r['adapter'] not in set(ADAPTERS) | ALIASES):
            raise ValueError('Unknown reviewer adapter')
        if 'model' in r:
            model_id(r['model'])
        if 'effort' in r and (not isinstance(r['effort'], str) or
                              r['effort'] not in {'default'} | set().union(*(a.efforts for a in ADAPTERS.values()))):
            raise ValueError('Unknown reviewer effort')
    for key, limit in [('maxRounds', 10), ('timeoutSeconds', 3600)]:
        if key in data and (type(data[key]) is not int or not 1 <= data[key] <= limit):
            raise ValueError(f'{key} must be an integer in 1..{limit}')
    return data


def resolve(a):
    settings = dict(DEFAULT, reviewer=dict(DEFAULT['reviewer']))
    global_path = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'plan-first/config.json'
    paths = ([global_path] if global_path.exists() else []) + ([a.config] if a.config else [])
    for path in paths:
        data = read_config(path)
        settings['reviewer'].update(data.get('reviewer', {}))
        settings.update({k: v for k, v in data.items() if k != 'reviewer'})
    r = settings['reviewer']
    for key, override in [('adapter', a.reviewer), ('model', a.model), ('effort', a.effort)]:
        if override is not None:
            r[key] = override
    if a.max_rounds is not None:
        settings['maxRounds'] = a.max_rounds
    if a.timeout is not None:
        settings['timeoutSeconds'] = a.timeout
    if not 1 <= settings['maxRounds'] <= 10 or not 1 <= settings['timeoutSeconds'] <= 3600:
        raise ValueError('max-rounds must be 1..10 and timeout 1..3600 seconds')
    selection = r['adapter']
    if selection == 'auto':
        r['adapter'] = {'codex': 'claude', 'claude': 'codex'}.get(a.planner)
        if not r['adapter']:
            raise ValueError('Unknown planner: choose an explicit reviewer adapter')
    elif selection == 'same-as-planner':
        r['adapter'] = a.planner
    adapter = get_adapter(r['adapter'])
    if a.planner_model:
        model_id(a.planner_model)
    same_model_requested = r['model'] == 'same-as-planner'
    if same_model_requested:
        if r['adapter'] != a.planner or not a.planner_model:
            raise ValueError('Same-model review requires the same native adapter and verified --planner-model')
        r['model'] = exact_model_id(a.planner_model)
    else:
        model_id(r['model'])
    if r['effort'] != 'default' and r['effort'] not in adapter.efforts:
        raise ValueError(f'Unsupported effort for {r["adapter"]}: {r["effort"]}')
    executable = shutil.which(r['adapter'])
    if not executable:
        raise ValueError(f'{r["adapter"]} is not installed or not on PATH')
    r['executable'] = os.path.abspath(executable)
    r['selection'] = selection
    r['same_model_requested'] = same_model_requested
    return settings
