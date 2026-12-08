"""Offline tests for the shared Markdown output contract."""
from pathlib import Path
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from plan_format import SECTIONS, validate_plan


def fixture(level='LIGHTWEIGHT'):
    sections = ['# Example']
    for name in SECTIONS:
        text = 'A meaningful example.'
        if name == 'Executive Summary':
            text = (f'- Plan detail: {level}\n- Implementation readiness: READY\n'
                    '- Complexity: LOW\n- Risk level: LOW\nA short explanation.')
        sections.extend([f'## {name}', text])
    return '\n\n'.join(sections) + '\n'


class PlanFormatTests(unittest.TestCase):
    def test_all_detail_levels(self):
        for level in ('LIGHTWEIGHT', 'STANDARD', 'DETAILED'):
            with self.subTest(level=level):
                validate_plan(fixture(level))

    def test_missing_duplicate_and_wrong_order(self):
        for text in (fixture().replace('## Scope', '## Other'),
                     fixture().replace('## Scope', '## Scope\n## Scope'),
                     fixture().replace('## Scope', '## Technical Approach').replace('## Technical Approach\n\nA meaningful example.\n\n## Implementation Plan', '## Scope\n\nA meaningful example.\n\n## Implementation Plan')):
            with self.assertRaises(ValueError):
                validate_plan(text)

    def test_required_labels_and_nonempty_sections(self):
        for text in (fixture().replace('- Risk level: LOW', '- Risk level: maybe'),
                     fixture().replace('- Complexity: LOW', ''),
                     fixture().replace('- Plan detail: LIGHTWEIGHT', '- Plan detail: STANDARD\n- Plan detail: LIGHTWEIGHT'),
                     fixture().replace('## Scope\n\nA meaningful example.', '## Scope')):
            with self.assertRaises(ValueError):
                validate_plan(text)

    def test_fenced_payload_does_not_change_headings(self):
        validate_plan(fixture().replace('## Recommended Ticket Actions',
            '## Recommended Ticket Actions\n\n```markdown\n# Child issue\n## Scope\nDraft payload\n```'))
        with self.assertRaises(ValueError):
            validate_plan(fixture().replace('## Scope', '```\n## Scope'))
        with self.assertRaises(ValueError):
            validate_plan(fixture().replace('- Risk level: LOW', '```\n- Risk level: LOW\n```'))

    def test_public_example_matches_contract(self):
        example = SCRIPTS.parents[2] / 'examples' / 'PLAN.md'
        if not example.is_file():
            self.skipTest('Repository example is not part of the standalone skill archive')
        validate_plan(example.read_text())
