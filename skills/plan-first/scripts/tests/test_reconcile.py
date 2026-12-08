"""Offline integration tests with fake CLI executables. No provider calls."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import uuid

SCRIPT = Path(__file__).resolve().parents[1] / 'reconcile.py'
FAKE = r'''
import json, os, pathlib, sys, time, uuid
agent = pathlib.Path(sys.argv[0]).name
args = sys.argv[1:]
prompt = sys.stdin.read()
log = pathlib.Path(os.environ['FAKE_LOG'])
previous = [json.loads(line) for line in log.read_text().splitlines()] if log.exists() else []
if agent == 'claude':
    flag = '--resume' if '--resume' in args else '--session-id'
    sid = args[args.index(flag)+1]
else:
    flag = 'resume' if 'resume' in args else 'new'
    sid = args[args.index('resume')+1] if flag == 'resume' else str(uuid.uuid4())
if flag in ('resume', '--resume'):
    assert any(x['sid'] == sid and x['agent'] == agent for x in previous), 'unknown session'
assert os.environ['PLAN_FIRST_CHILD'] == '1'
assert os.environ['TICKET_PLANNING_CHILD'] == '1'
with log.open('a') as f:
    f.write(json.dumps(dict(agent=agent, args=args, sid=sid, prompt=prompt, flag=flag))+'\n')
behavior = os.environ.get('FAKE_BEHAVIOR', 'REVISE')
if behavior == 'timeout':
    if agent == 'codex':
        print(json.dumps(dict(type='thread.started', thread_id=sid)), flush=True)
    time.sleep(10)
if behavior == 'wrong-id':
    sid = str(uuid.uuid4())
if behavior == 'malformed':
    print('not JSON'); sys.exit(0)
response = 'invalid verdict' if behavior == 'invalid-verdict' else 'VERDICT: ' + (behavior if behavior in ('ALIGNED','REVISE','NEEDS_DECISION') else 'ALIGNED') + '\nReview finding R1-01.'
if agent == 'claude':
    print(json.dumps(dict(type='result', subtype='success', is_error=behavior=='error', session_id=sid, result=response, modelUsage={os.environ['FAKE_REPORTED_MODEL']: {}} if os.environ.get('FAKE_REPORTED_MODEL') else {})))
else:
    print(json.dumps(dict(type='thread.started', thread_id=sid)))
    print(json.dumps(dict(type='item.completed', item=dict(type='agent_message', text='intermediate message'))))
    print(json.dumps(dict(type='item.completed', item=dict(type='agent_message', text=response))))
    print(json.dumps(dict(type='turn.failed' if behavior=='error' else 'turn.completed')))
if behavior=='error': sys.exit(1)
'''


class Integration(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.repo = self.root / 'repo'
        self.repo.mkdir()
        self.bin = self.root / 'bin'
        self.bin.mkdir()
        for cli in ('claude', 'codex'):
            f = self.bin / cli
            f.write_text('#!' + sys.executable + '\n' + FAKE)
            f.chmod(0o700)
        self.context = self.root / 'context.md'
        self.context.write_text('Original ticket context AC1')
        self.plan = self.root / 'draft.md'
        self.write_draft('Plan version one')
        self.out = self.root / 'private-run'
        self.log = self.root / 'cli.log'
        self.env = {key: value for key, value in os.environ.items() if not key.startswith('GIT_')}
        self.env.update(PATH=str(self.bin) + os.pathsep + os.environ.get('PATH', ''),
                        FAKE_LOG=str(self.log), GIT_CONFIG_GLOBAL=os.devnull,
                        GIT_CONFIG_NOSYSTEM='1', GIT_CEILING_DIRECTORIES=str(self.root.resolve()))
        self.env.pop('TICKET_PLANNING_CHILD', None)
        self.env.pop('PLAN_FIRST_CHILD', None)
        self.env['XDG_CONFIG_HOME'] = str(self.root / 'config')
        self.env.pop('FAKE_REPORTED_MODEL', None)
        subprocess.run(['git', 'init', '--quiet', '--template='], cwd=self.repo,
                       env=self.env, check=True, timeout=10)

    def write_draft(self, text, actions='None - The work needs no tracker changes.'):
        readiness = 'BLOCKED' if 'Readiness: BLOCKED' in text else 'READY'
        self.plan.write_text(
            '# Synthetic fixture\n\n## Executive Summary\n'
            f'- Implementation readiness: {readiness}\n'
            '- Plan detail: LIGHTWEIGHT\n- Complexity: LOW\n- Risk level: LOW\n'
            'Synthetic evidence.\n\n## Ticket Assessment\nAC1: example.\n'
            f'## Recommended Ticket Actions\n\n{actions}\n\n'
            '## Dependencies & Related Work\nSynthetic only.\n'
            '## Scope\nOne fixture.\n## Technical Approach\nExample.\n'
            '## Implementation Plan\n' + text + '\n'
            '## Verification Matrix\nNot run.\n## Risks & Open Decisions\nNone in fixture.\n'
            '## Review Summary\nSee fixture.\n## Definition of Done\n- [ ] AC1.\n')

    def call(self, action, *args, behavior='REVISE', ok=True, out=None, child=False):
        env = dict(self.env, FAKE_BEHAVIOR=behavior)
        if child:
            env['PLAN_FIRST_CHILD']='1'
        p = subprocess.run([sys.executable, str(SCRIPT), action, '--out', str(out or self.out), *map(str,args)],
                           capture_output=True, text=True, env=env, timeout=20)
        self.assertEqual(p.returncode == 0, ok, p.stderr + p.stdout)
        return json.loads(p.stdout) if ok else p.stderr

    def init(self, planner='codex', rounds=3, timeout=10, options=(), **kw):
        return self.call('init','--repo',self.repo,'--ticket','owner/repo#204','--planner',planner,
                         '--context',self.context,'--max-rounds',rounds,'--timeout',timeout,'--approved',*options,**kw)

    def review(self, **kw):
        return self.call('review','--plan',self.plan,**kw)

    def logs(self):
        return [json.loads(x) for x in self.log.read_text().splitlines()]

    def continuity(self, planner, reviewer):
        self.init(planner)
        one = self.review()
        self.write_draft('Plan v2\nR1-01 ACCEPTED evidence')
        two = self.review(behavior='ALIGNED')
        self.assertEqual(one['session_id'],two['session_id'])
        logs=self.logs()
        self.assertEqual([x['agent'] for x in logs],[reviewer,reviewer])
        self.assertIn(logs[1]['flag'], ('resume','--resume'))
        self.assertIn('Original ticket context AC1',logs[0]['prompt'])
        self.assertNotIn('Original ticket context AC1',logs[1]['prompt'])
        self.assertIn('R1-01 ACCEPTED',logs[1]['prompt'])
        self.call('finalize','--status','ALIGNED',ok=False)
        final=self.call('finalize','--status','ALIGNED','--planner-confirmed')
        self.assertIn('Plan v2',Path(final['plan']).read_text())
        self.assertEqual(Path(final['plan']).name, 'PLAN.md')
        self.assertEqual(Path(final['review_log']).name, 'REVIEW-LOG.md')
        self.assertTrue(Path(final['plan']).read_text().endswith(self.plan.read_text()))
        self.assertIn('Human authorization: not granted', Path(final['plan']).read_text())
        self.assertEqual(self.call('status')['final_status'],'ALIGNED')
        self.review(ok=False)

    def test_codex_parent_claude_resume(self): self.continuity('codex','claude')
    def test_claude_parent_codex_resume(self): self.continuity('claude','codex')

    def test_codex_reviewer_rejects_gitless_directory(self):
        self.repo = self.root / 'gitless'
        self.repo.mkdir()
        error = self.init('claude', ok=False)
        self.assertIn('Codex reviewer requires --repo to point inside a Git working tree', error)
        self.assertFalse(self.out.exists())
        self.assertFalse(self.log.exists())

        state = self.init()
        self.assertEqual(state['reviewer'], 'claude')
        self.assertIsNone(state['git'])
        self.review()

    def test_codex_reviewer_requires_git_on_path(self):
        self.env['PATH'] = str(self.bin)
        error = self.init('claude', ok=False)
        self.assertIn('Codex reviewer requires Git on PATH', error)
        self.assertFalse(self.out.exists())

    def test_wrong_session_id(self):
        self.init(); self.review()
        self.assertIn('different session ID',self.review(behavior='wrong-id',ok=False))
        self.call('finalize','--status','ALIGNED','--planner-confirmed',ok=False)
        self.call('finalize','--status','REVIEW INCOMPLETE','--reason','Session mismatch')

    def test_review_limit(self):
        self.init(rounds=1); self.review()
        self.assertIn('limit reached',self.review(ok=False))
        self.call('finalize','--status','ALIGNED','--planner-confirmed',ok=False)
        self.call('finalize','--status','NOT ALIGNED','--reason','Material finding unresolved')

    def test_timeout_resume_same_codex(self):
        self.init('claude',timeout=4)
        self.assertIn('timed out',self.review(behavior='timeout',ok=False))
        state=self.call('status'); self.assertTrue(state['session_id']); self.assertTrue(state['pending'])
        self.review(ok=False)
        self.write_draft('different plan'); self.call('review','--plan',self.plan,'--retry',ok=False)
        self.write_draft('Plan version one')
        result=self.call('review','--plan',self.plan,'--retry',behavior='ALIGNED')
        self.assertEqual(result['session_id'],state['session_id'])
        self.assertEqual(result['round'],1)

    def test_invalid_verdict_and_retry(self):
        self.init(); self.review(behavior='invalid-verdict',ok=False)
        state=self.call('status'); self.assertEqual(state['completed'],0)
        self.review(ok=False)
        result=self.call('review','--plan',self.plan,'--retry',behavior='ALIGNED')
        self.assertEqual(state['session_id'],result['session_id'])

    def test_provider_error(self):
        for planner in ('codex','claude'):
            with self.subTest(planner=planner):
                self.out=self.root/planner
                self.init(planner); self.review(behavior='error',ok=False)
                self.assertEqual(self.call('status')['completed'],0)
                self.call('finalize','--status','REVIEW INCOMPLETE','--reason','CLI failed')

    def test_ticket_isolation_and_recursion(self):
        self.init(); a=self.review()
        self.out=self.root/'second'; self.init(); b=self.review()
        self.assertNotEqual(a['session_id'],b['session_id'])
        self.call('status',child=True,ok=False)

    def test_archived_plan_mutation_blocks_approval(self):
        self.init(); result=self.review(behavior='ALIGNED')
        Path(result['plan']).write_text('unreviewed edit')
        self.call('finalize','--status','ALIGNED','--planner-confirmed',ok=False)

    def test_ticket_actions_reviewed_and_bound_to_draft(self):
        self.init(options=('--planner-model', 'planner-test-1', '--planner-effort', 'xhigh',
                           '--model', 'reviewer-alias', '--effort', 'high'))
        actions = (
            '| ID | Action | Target | Priority / trigger | Dependencies | Evidence / reason | Status |\n'
            '| --- | --- | --- | --- | --- | --- | --- |\n'
            '| T01 | ADD_BLOCKED_BY | https://example.com/web/issues/227 | Before work starts | None | '
            'The consumer needs the upstream API. | PROPOSED |\n\n'
            '### T01 - Exact payload\n\n'
            '```text\n'
            'Blocked issue: https://example.com/web/issues/227\n'
            'Prerequisite issue: https://example.com/web/issues/204\n'
            'Unblock condition: Merge the upstream API and verify its consumer contract.\n'
            '```'
        )
        self.write_draft('Readiness: BLOCKED', actions)
        first = self.review()
        self.write_draft('Readiness: BLOCKED\nR1-01 ACCEPTED', actions)
        self.env['FAKE_REPORTED_MODEL'] = 'reviewer-test-2'
        second = self.review(behavior='ALIGNED')
        prompt = self.logs()[-1]['prompt']
        self.assertIn('tracker action', prompt.lower())
        self.assertIn(actions, prompt)
        self.assertEqual(first['session_id'], second['session_id'])
        result = self.call('finalize','--status','ALIGNED','--planner-confirmed')
        self.assertEqual(result['draft_sha256'], hashlib.sha256(self.plan.read_bytes()).hexdigest())
        self.assertIn('Readiness: BLOCKED', Path(result['plan']).read_text())
        log = Path(result['review_log']).read_text()
        self.assertIn('Round 1 - REVISE', log)
        self.assertIn('Round 2 - ALIGNED', log)
        self.assertIn(result['draft_sha256'], log)
        self.assertIn('independent of execution readiness', log)
        destination = self.repo / 'docs/plans/issue-204.md'
        delivered = subprocess.run(
            [sys.executable, str(SCRIPT.with_name('deliver.py')), '--out', str(self.out),
             '--destination', str(destination)],
            cwd=self.repo, env=self.env, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(delivered.returncode, 0, delivered.stderr)
        self.assertEqual(list(destination.parent.iterdir()), [destination])
        header, separator, body = destination.read_bytes().partition(b'\n\n')
        self.assertTrue(separator)
        self.assertIn(b'ALIGNED', header)
        self.assertIn(b'Planner model (supplied): `planner-test-1`', header)
        self.assertIn(b'Planner effort (supplied): `xhigh`', header)
        self.assertIn(b'Reviewer model (requested): `reviewer-alias`', header)
        self.assertIn(b'Reviewer effort (requested): `high`', header)
        self.assertIn(b'Model usage (CLI-reported, latest completed pass): `reviewer-test-2`', header)
        self.assertIn(result['draft_sha256'].encode(), header)
        self.assertEqual(body, self.plan.read_bytes())
        self.assertNotIn(b'REVIEW-LOG.md', header)
        self.assertNotIn(str(self.out).encode(), header)

    def test_missing_action_payload_fails_before_contacting_reviewer(self):
        self.init()
        self.write_draft('Example work', 'T01 — Comment on #227 once the prerequisite lands.')
        error = self.review(ok=False)
        self.assertIn('ticket action', error.lower())
        self.assertFalse(self.log.exists())

    def test_legacy_v5_run_can_resume_and_finalize_with_previous_action_format(self):
        state = self.init()
        del state['require_action_payloads']
        del state['planner_effort']
        (self.out / 'state.json').write_text(json.dumps(state))
        self.write_draft('Example work', 'No tracker coordination is needed.')
        first = self.review()
        second = self.review(behavior='ALIGNED')
        self.assertEqual(first['session_id'], second['session_id'])
        result = self.call('finalize', '--status', 'ALIGNED', '--planner-confirmed')
        self.assertTrue(Path(result['plan']).read_bytes().endswith(self.plan.read_bytes()))

    def test_prior_review_integrity(self):
        self.init(); first = self.review(); self.review(behavior='ALIGNED')
        Path(first['review']).write_text('tampered review')
        self.call('finalize','--status','ALIGNED','--planner-confirmed',ok=False)

    def test_original_context_integrity(self):
        self.init(); (self.out/'ticket-context.md').write_text('changed context')
        self.review(ok=False)

    def test_old_protocol_state_is_not_approved(self):
        self.init(); state = self.call('status'); state['version'] = 4
        (self.out/'state.json').write_text(json.dumps(state))
        self.call('status',ok=False)

    def test_same_adapter_exact_model_new_and_resume(self):
        for planner, model in [('codex', 'test-gpt-1'), ('claude', 'claude-test-1')]:
            with self.subTest(planner=planner):
                self.out = self.root / planner
                parent_id = str(uuid.uuid4())
                state = self.init(planner, options=('--reviewer','same-as-planner','--model','same-as-planner',
                                  '--planner-model',model,'--planner-session-id',parent_id,'--effort','high'))
                self.assertEqual(state['reviewer'], planner)
                first = self.review(); second = self.review(behavior='ALIGNED')
                self.assertEqual(first['session_id'], second['session_id'])
                self.assertNotEqual(first['session_id'], parent_id)
                for invocation in self.logs()[-2:]:
                    self.assertEqual(invocation['agent'], planner)
                    args = invocation['args']
                    self.assertEqual(args[args.index('--model')+1], model)
                    self.assertIn('high' if planner == 'claude' else 'model_reasoning_effort="high"',args)
                self.call('finalize','--status','ALIGNED','--planner-confirmed')

    def test_unknown_exact_model_refused(self):
        opts = ('--reviewer','same-as-planner','--model','same-as-planner')
        self.init(options=opts, ok=False)
        self.init(options=opts+('--planner-model','opus'), ok=False)
        self.assertFalse(self.log.exists())

    def test_config_precedence_and_frozen_settings(self):
        global_config = Path(self.env['XDG_CONFIG_HOME']) / 'plan-first/config.json'
        global_config.parent.mkdir(parents=True)
        global_config.write_text(json.dumps({'reviewer': {'adapter':'claude','model':'opus','effort':'medium'}, 'maxRounds':5}))
        profile = self.root / 'profile.json'
        profile.write_text(json.dumps({'reviewer': {'model':'sonnet'}, 'maxRounds':4}))
        state = self.call('init','--repo',self.repo,'--ticket','example#1','--planner','codex',
                          '--context',self.context,'--config',profile,'--effort','high','--approved')
        self.assertEqual(state['max_rounds'],4)
        self.assertEqual(state['reviewer_settings']['model'],'sonnet')
        self.assertEqual(state['reviewer_settings']['effort'],'high')
        self.review()
        profile.write_text('{"reviewer":{"model":"opus"}}')
        self.review()
        for invocation in self.logs():
            self.assertIn('sonnet',invocation['args'])
            self.assertNotIn('opus',invocation['args'])

    def test_config_rejects_commands_and_invalid_values(self):
        profile = self.root / 'profile.json'
        for payload in ({'reviewer':{'command':'echo pwn'}},{'reviewer':{'adapter':'evil'}},
                        {'reviewer':{'model':'--dangerously-skip-permissions'}}, {'maxRounds':True}):
            profile.write_text(json.dumps(payload))
            self.init(options=('--config',profile),ok=False)
        self.init(options=('--reviewer','claude','--effort','minimal'),ok=False)
        self.assertFalse(self.log.exists())

    def test_unknown_host_explicit_adapter(self):
        self.init('other-host',ok=False)
        state = self.init('other-host',options=('--reviewer','claude'))
        self.assertEqual(state['reviewer'],'claude')
        self.review()

    def test_reported_model_mismatch(self):
        self.init('claude',options=('--reviewer','same-as-planner','--model','same-as-planner',
                                    '--planner-model','claude-test-1'))
        self.env['FAKE_REPORTED_MODEL'] = 'claude-different-1'
        self.assertIn('no silent substitution',self.review(behavior='ALIGNED',ok=False))
        self.assertEqual(self.call('status')['completed'],0)

    def test_invalid_format_rejected_before_provider(self):
        self.init()
        self.plan.write_text('# Invalid\n## Scope\nMissing required sections.\n')
        self.assertIn('Plan format:', self.review(ok=False))
        self.assertFalse(self.log.exists())
        self.assertIsNone(self.call('status')['pending'])
        self.write_draft('Valid revision')
        self.review(behavior='ALIGNED')
        self.call('finalize','--status','ALIGNED','--planner-confirmed')

    def test_needs_decision(self):
        self.init(); self.review(behavior='NEEDS_DECISION')
        self.call('finalize','--status','NEEDS DECISION','--reason','Missing contract')


if __name__ == '__main__': unittest.main(verbosity=2)
