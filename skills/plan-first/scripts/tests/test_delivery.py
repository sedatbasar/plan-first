"""Offline tests for the user-facing plan handoff."""

from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from test_plan_format import fixture
from deliver import install

SCRIPT = Path(__file__).resolve().parents[1] / 'deliver.py'


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.draft = self.root / 'draft.md'
        self.body = fixture().replace('Example', 'Nouveau plan').rstrip('\n').replace('\n', '\r\n').encode()
        self.draft.write_bytes(self.body)
        self.destination = self.root / 'repo' / 'docs' / 'plans' / 'issue-234.md'
        self.env = dict(os.environ, PYTHONDONTWRITEBYTECODE='1')
        self.env.pop('PLAN_FIRST_CHILD', None)
        self.env.pop('TICKET_PLANNING_CHILD', None)

    def invoke(self, *arguments, destination=None, env=None):
        return subprocess.run(
            [sys.executable, str(SCRIPT), '--destination', str(destination or self.destination),
             *map(str, arguments)],
            capture_output=True, text=True, timeout=10, env=env or self.env,
        )

    def fallback(self, *options, mode='unreviewed', status='REVIEW INCOMPLETE', passes=0, draft=None,
                 **overrides):
        return self.invoke('--draft', draft or self.draft, '--review-mode', mode,
                           '--review-status', status, '--completed-passes', passes, *options, **overrides)

    def archive(self, status, *, pending=False):
        archive = self.root / 'private'
        archive.mkdir()
        body = fixture(actions='Previously valid action prose.').encode()
        (archive / 'plan-01.md').write_bytes(body)
        (archive / 'PLAN.md').write_text('Private export with paths and failure details.')
        (archive / 'REVIEW-LOG.md').write_text('Private reviewer transcript.')
        entry = {'plan': 'plan-01.md', 'plan_sha256': hashlib.sha256(body).hexdigest(), 'verdict': 'ALIGNED'}
        state = {'version': 5, 'final_status': status, 'reviewer': 'claude',
                 'last': None if pending else entry, 'pending': entry if pending else None,
                 'completed': 0 if pending else 1, 'session_id': 'private-session'}
        (archive / 'state.json').write_text(json.dumps(state))
        return archive, body

    def assert_delivery(self, result, body, mode, status, passes):
        self.assertEqual(result.returncode, 0, result.stderr)
        header, written_body = self.destination.read_bytes().split(b'\n\n', 1)
        self.assertEqual(written_body, body)
        digest = hashlib.sha256(body).hexdigest()
        self.assertEqual(json.loads(result.stdout)['draft_sha256'], digest)
        self.assertIn(f'> Review mode: {mode}'.encode(), header)
        self.assertIn(f'> Review status: {status}'.encode(), header)
        self.assertIn(f'> Review passes completed: {passes}'.encode(), header)
        self.assertIn(digest.encode(), header)
        self.assertEqual(list(self.destination.parent.iterdir()), [self.destination])

    def test_unreviewed_delivery_preserves_exact_body_and_is_idempotent(self):
        self.assert_delivery(self.fallback(), self.body, 'Unreviewed', 'REVIEW INCOMPLETE', 0)
        before = self.destination.stat()
        self.assertEqual(self.fallback().returncode, 0)
        self.assertEqual(self.destination.stat().st_ino, before.st_ino)

    def test_fallback_rejects_missing_payload_before_writing(self):
        self.draft.write_text(fixture(actions='T01 — Comment on #234.'))
        result = self.fallback()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('action table', result.stderr)
        self.assertFalse(self.destination.parent.exists())

    def test_aligned_native_delivery_keeps_private_archive_separate(self):
        archive, body = self.archive('ALIGNED')
        self.assertIn('metadata comes from the finalized archive',
                      self.invoke('--out', archive, '--planner-model', 'replacement-model').stderr)
        self.assertFalse(self.destination.exists())
        result = self.invoke('--out', archive)
        self.assert_delivery(result, body, 'Independent CLI (Claude Code reviewer)', 'ALIGNED', 1)
        for private in ('private-session', 'Private export', 'REVIEW-LOG.md', 'plan-01.md', str(archive)):
            self.assertNotIn(private.encode(), self.destination.read_bytes())
        self.assertEqual((archive / 'PLAN.md').read_text(), 'Private export with paths and failure details.')

    def test_native_delivery_only_exports_model_shaped_usage_values(self):
        archive, body = self.archive('ALIGNED')
        state_path = archive / 'state.json'
        state = json.loads(state_path.read_text())
        state['last']['reported_models'] = ['claude-test-1', 'claude-test-2', '\n Untrusted Markdown']
        state_path.write_text(json.dumps(state))

        self.assert_delivery(self.invoke('--out', archive), body, 'Independent CLI (Claude Code reviewer)',
                             'ALIGNED', 1)
        header = self.destination.read_bytes().split(b'\n\n', 1)[0]
        self.assertIn(b'Model usage (CLI-reported, latest completed pass): `claude-test-1`, `claude-test-2`', header)
        self.assertNotIn(b'Untrusted Markdown', header)

    def test_incomplete_native_delivery_preserves_pending_draft(self):
        archive, body = self.archive('REVIEW INCOMPLETE', pending=True)
        result = self.invoke('--out', archive)
        self.assert_delivery(result, body, 'Independent CLI (Claude Code reviewer)', 'REVIEW INCOMPLETE', 0)

    def test_native_source_must_be_finalized_and_unchanged(self):
        archive, _ = self.archive(None)
        self.assertIn('Finalize the native review', self.invoke('--out', archive).stderr)
        state_path = archive / 'state.json'
        state = json.loads(state_path.read_text())
        state['final_status'] = 'ALIGNED'
        state_path.write_text(json.dumps(state))
        (archive / 'plan-01.md').write_text('Altered body.')
        self.assertIn('Archived plan changed', self.invoke('--out', archive).stderr)
        self.assertFalse(self.destination.exists())

    def test_fallback_provenance_matches_mode_and_passes(self):
        for mode, status, passes in (
            ('unreviewed', 'ALIGNED', 0),
            ('unreviewed', 'REVIEW INCOMPLETE', 1),
            ('self-review', 'ALIGNED', 1),
            ('self-review', 'SELF-REVIEWED', 0),
            ('manual-relay', 'ALIGNED', 0),
            ('independent-subagent', 'SELF-REVIEWED', 1),
        ):
            with self.subTest(mode=mode, status=status, passes=passes):
                result = self.fallback(mode=mode, status=status, passes=passes)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(self.destination.exists())
        self.assert_delivery(self.fallback(mode='independent-subagent', status='ALIGNED', passes=2),
                             self.body, 'Independent subagent', 'ALIGNED', 2)

    def test_fallback_records_supplied_settings_for_known_models(self):
        options = ('--planner-model', 'planner-test-1', '--planner-effort', 'high',
                   '--reviewer-model', 'reviewer-test-1', '--reviewer-effort', 'medium')
        self.assertIn('Separate reviewer metadata requires an independent reviewer', self.fallback(*options).stderr)
        self.assertFalse(self.destination.exists())
        result = self.fallback(*options, mode='independent-subagent', status='ALIGNED', passes=1)
        self.assert_delivery(result, self.body, 'Independent subagent', 'ALIGNED', 1)
        header = self.destination.read_bytes().split(b'\n\n', 1)[0]
        self.assertIn(b'Planner model (supplied): `planner-test-1`', header)
        self.assertIn(b'Planner effort (supplied): `high`', header)
        self.assertIn(b'Reviewer model (supplied): `reviewer-test-1`', header)
        self.assertIn(b'Reviewer effort (supplied): `medium`', header)

    def test_existing_plan_requires_the_current_digest(self):
        original = b'An existing staged draft.\n'
        new = b'An edit made during review.\n'
        self.destination.parent.mkdir(parents=True)
        self.destination.write_bytes(original)
        self.assertIn('destination exists or changed', self.fallback().stderr)
        old_digest = hashlib.sha256(original).hexdigest()
        self.destination.write_bytes(new)
        result = self.fallback('--replace-sha256', old_digest)
        self.assertIn('destination exists or changed', result.stderr)
        self.assertEqual(self.destination.read_bytes(), new)
        self.assert_delivery(self.fallback('--replace-sha256', hashlib.sha256(new).hexdigest()),
                             self.body, 'Unreviewed', 'REVIEW INCOMPLETE', 0)

    def test_deleted_plan_is_not_recreated_using_its_old_digest(self):
        result = self.fallback('--replace-sha256', hashlib.sha256(b'deleted file').hexdigest())
        self.assertIn('destination disappeared', result.stderr)
        self.assertFalse(self.destination.parent.exists())

    def test_editor_save_during_staging_is_preserved(self):
        self.destination.parent.mkdir(parents=True)
        original = b'Original approved plan.\n'
        changed = b'User saved a change during staging.\n'
        self.destination.write_bytes(original)
        change_permissions = os.fchmod

        def save_edit(descriptor, mode):
            self.destination.write_bytes(changed)
            return change_permissions(descriptor, mode)

        with patch('deliver.os.fchmod', side_effect=save_edit):
            with self.assertRaisesRegex(ValueError, 'destination changed while staging'):
                install(self.destination, b'New PlanFirst body.\n', hashlib.sha256(original).hexdigest())
        self.assertEqual(self.destination.read_bytes(), changed)
        self.assertEqual(list(self.destination.parent.iterdir()), [self.destination])

    def test_concurrent_replacements_of_one_revision_only_allow_one(self):
        self.destination.parent.mkdir(parents=True)
        original = b'Current plan.\n'
        self.destination.write_bytes(original)
        other = self.root / 'alternate.md'
        other.write_text(fixture().replace('Example', 'Alternate plan'))
        expected = hashlib.sha256(original).hexdigest()
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(
                lambda draft: self.fallback('--replace-sha256', expected, draft=draft),
                (self.draft, other),
            ))
        self.assertEqual(sorted(result.returncode for result in results), [0, 1])
        self.assertIn(self.destination.read_bytes().split(b'\n\n', 1)[1],
                      (self.body, other.read_bytes()))
        self.assertEqual(list(self.destination.parent.iterdir()), [self.destination])

    def test_cannot_replace_the_input_archive_or_symlinks(self):
        result = self.fallback(destination=self.draft)
        self.assertIn('separate from the source draft', result.stderr)
        self.assertEqual(self.draft.read_bytes(), self.body)
        archive, _ = self.archive('ALIGNED')
        result = self.invoke('--out', archive, destination=archive / 'PLAN.md')
        self.assertIn('outside the private review archive', result.stderr)
        self.destination.parent.mkdir(parents=True)
        self.destination.symlink_to(self.root / 'uncreated.md')
        self.assertIn('without a symlink', self.fallback().stderr)
        self.assertTrue(self.destination.is_symlink())

    def test_reviewer_cannot_deliver_a_plan(self):
        for guard in ('PLAN_FIRST_CHILD', 'TICKET_PLANNING_CHILD'):
            with self.subTest(guard=guard):
                result = self.fallback(env=dict(self.env, **{guard: '1'}))
                self.assertIn('Recursive reviewer invocation forbidden', result.stderr)
                self.assertFalse(self.destination.exists())


if __name__ == '__main__':
    unittest.main()
