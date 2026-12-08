"""Offline tests for the shared Markdown output contract."""
from pathlib import Path
import sys
import unittest

SCRIPTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SCRIPTS))
from plan_format import ACTION_SECTION, SECTIONS, validate_plan


COMMENT_ROW = '| T01 | COMMENT | example/web#204 | After merge | None | Explain the new contract | PROPOSED |'
BLOCKER_ROW = ('| T02 | ADD_BLOCKED_BY | example/web#204 | Before integration | '
               'example/api#219 | Integration needs the API contract | PROPOSED |')
BLOCKER_PAYLOAD = ('Blocked issue: example/web#204\n'
                   'Prerequisite issue: example/api#219\n'
                   'Unblock condition: Version 2 of the API is available.\n')


def fixture(level='LIGHTWEIGHT', *, actions='None - The existing ticket needs no tracker changes.'):
    sections = ['# Example']
    for name in SECTIONS:
        text = 'A meaningful example.'
        if name == 'Executive Summary':
            text = (f'- Plan detail: {level}\n- Implementation readiness: READY\n'
                    '- Complexity: LOW\n- Risk level: LOW\nA short explanation.')
        elif name == ACTION_SECTION:
            text = actions
        sections.extend([f'## {name}', text])
    return '\n\n'.join(sections) + '\n'


def table(*rows):
    return '\n'.join((
        '| ID | Action | Target | Priority / trigger | Dependencies | Evidence / reason | Status |',
        '| --- | --- | --- | --- | --- | --- | --- |',
        *rows,
    ))


def payload(action_id, body='Describe the new contract.', fence='```'):
    return f'\n\n### {action_id} - Exact payload\n\n{fence}text\n{body}\n{fence}'


class PlanFormatTests(unittest.TestCase):
    def test_all_detail_levels(self):
        for level in ('LIGHTWEIGHT', 'STANDARD', 'DETAILED'):
            with self.subTest(level=level):
                validate_plan(fixture(level), require_action_payloads=True)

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

    def test_legacy_plan_with_vague_action_remains_valid(self):
        text = fixture(actions='T01 — Coordinate with #204 after merge.')
        validate_plan(text)
        with self.assertRaisesRegex(ValueError, 'action table or a standalone'):
            validate_plan(text, require_action_payloads=True)

    def test_no_action_requires_standalone_rationale(self):
        for value in ('None', 'Not applicable', 'Unknown'):
            with self.subTest(value=value):
                validate_plan(fixture(actions=f'{value} - No tracker is available.'),
                              require_action_payloads=True)
        for value in ('None', 'None - [reason]', 'None - No tracker.\n\nAction later.'):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, 'standalone'):
                    validate_plan(fixture(actions=value), require_action_payloads=True)

    def test_exact_fenced_payload_ignores_quoted_table_and_headings(self):
        quoted = '# Child issue\n## Scope\n' + table(BLOCKER_ROW)
        quoted += '\n### T02 - Exact payload\n```\nNested example\n```'
        actions = table(COMMENT_ROW) + payload('T01', quoted, fence='````')
        validate_plan(fixture(actions=actions), require_action_payloads=True)

    def test_ignored_quoted_table_cannot_define_actions(self):
        actions = '```text\n' + table(COMMENT_ROW) + '\n```'
        with self.assertRaisesRegex(ValueError, 'action table or a standalone'):
            validate_plan(fixture(actions=actions), require_action_payloads=True)

    def test_proposal_requires_nonempty_fenced_payload(self):
        for proposed, error in (
            (table(COMMENT_ROW), 'missing ### T01'),
            (table(COMMENT_ROW) + '\n\n### T01 - Exact payload\n\nUnfenced text.', 'nonempty fenced'),
            (table(COMMENT_ROW) + payload('T01', ''), 'nonempty fenced'),
            (table(COMMENT_ROW) + payload('T01', '{{Exact payload}}'), 'nonempty fenced'),
        ):
            with self.subTest(proposed=proposed):
                with self.assertRaisesRegex(ValueError, error):
                    validate_plan(fixture(actions=proposed), require_action_payloads=True)

    def test_orphan_and_duplicate_payloads_rejected(self):
        for action_id in ('T01', 'T02'):
            with self.subTest(action_id=action_id):
                proposed = table(COMMENT_ROW) + payload('T01') + payload(action_id)
                with self.assertRaisesRegex(ValueError, 'unmatched or duplicate payload'):
                    validate_plan(fixture(actions=proposed), require_action_payloads=True)

    def test_invalid_action_rows_rejected(self):
        for proposed, error in (
            (table(COMMENT_ROW, COMMENT_ROW), 'duplicate ticket action ID'),
            (table(COMMENT_ROW.replace('T01', 'T00')), 'invalid or duplicate'),
            (table(COMMENT_ROW.replace('example/web#204', '{{Target}}')), 'fill every field'),
            (table(COMMENT_ROW.replace('COMMENT', 'UNKNOWN_TYPE')), 'unknown ticket action type'),
            (table(COMMENT_ROW.replace('PROPOSED', 'APPLIED')), 'invalid ticket action status'),
        ):
            with self.subTest(proposed=proposed):
                with self.assertRaisesRegex(ValueError, error):
                    validate_plan(fixture(actions=proposed), require_action_payloads=True)

    def test_superseded_action_does_not_need_payload(self):
        actions = table(COMMENT_ROW.replace('T01', 'T102').replace('PROPOSED', 'SUPERSEDED'))
        validate_plan(fixture(actions=actions), require_action_payloads=True)

    def test_detached_action_row_is_rejected(self):
        actions = table(COMMENT_ROW) + '\n\n' + BLOCKER_ROW + payload('T01')
        with self.assertRaisesRegex(ValueError, 'keep all ticket action rows together'):
            validate_plan(fixture(actions=actions), require_action_payloads=True)

    def test_dependency_action_requires_direction_and_unblock_condition(self):
        for action in ('ADD_BLOCKED_BY', 'REMOVE_BLOCKED_BY'):
            with self.subTest(action=action):
                rows = table(BLOCKER_ROW.replace('ADD_BLOCKED_BY', action))
                validate_plan(fixture(actions=rows + payload('T02', BLOCKER_PAYLOAD)),
                              require_action_payloads=True)
                for line in BLOCKER_PAYLOAD.splitlines():
                    label = line.split(':', 1)[0]
                    omitted = BLOCKER_PAYLOAD.replace(line + '\n', '')
                    with self.subTest(label=label):
                        with self.assertRaisesRegex(ValueError, label):
                            validate_plan(fixture(actions=rows + payload('T02', omitted)),
                                          require_action_payloads=True)

    def test_public_example_matches_contract(self):
        example = SCRIPTS.parents[2] / 'examples' / 'PLAN.md'
        if not example.is_file():
            self.skipTest('Repository example is not part of the standalone skill archive')
        validate_plan(example.read_text(), require_action_payloads=True)
