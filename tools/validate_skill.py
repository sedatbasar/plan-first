"""Small offline structural check for this skill; not a general YAML parser."""
from pathlib import Path
import re
import sys

root = Path(sys.argv[1]).resolve()
text = (root / 'SKILL.md').read_text(encoding='utf-8')
parts = text.split('---\n', 2)
assert len(parts) == 3 and not parts[0], 'Missing frontmatter'
fields = dict(line.split(':', 1) for line in parts[1].splitlines() if line)
assert set(fields) == {'name', 'description', 'license'}, 'Unexpected metadata fields'
name = fields['name'].strip()
assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name) and name == root.name and len(name) <= 64
assert 0 < len(fields['description'].strip()) <= 1024
assert fields['license'].strip() == 'MIT' and (root / 'LICENSE').is_file(), 'Missing MIT license'
assert (root / 'agents/openai.yaml').is_file()
for link in re.findall(r'\]\(((?:references|assets)/[^)]+)\)', parts[2]):
    assert (root / link).is_file(), f'Missing reference: {link}'
assert (root / 'scripts/reconcile.py').is_file()
assert (root / 'scripts/deliver.py').is_file()
assert (root / 'assets/PLAN.template.md').is_file()
assert (root / 'scripts/plan_format.py').is_file()
print('Skill structural validation passed')
