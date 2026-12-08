#!/usr/bin/env python3
"""Write one user-facing plan from a finalized archive or a planner draft."""

import argparse
import errno
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import tempfile

from config import MODEL_TOKEN, effort_id, model_id
from plan_format import validate_plan
from reconcile import STATUSES, load, locked

REVIEWERS = {'claude': 'Claude Code', 'codex': 'Codex'}
MODES = {
    'independent-subagent': 'Independent subagent',
    'manual-relay': 'Manual relay (user-provided review)',
    'self-review': 'Self-review',
    'unreviewed': 'Unreviewed',
}
INCOMPLETE = 'REVIEW INCOMPLETE'
SELF_REVIEWED = 'SELF-REVIEWED'


def sha256(content):
    return hashlib.sha256(content).hexdigest()


def provenance_lines(fields):
    return ''.join(f'> {label}: `{value}`\n' for label, value in fields if value and value != 'default')


def native_draft(out):
    with locked(out):
        state = load(out)
        status = state['final_status']
        if status not in STATUSES:
            raise ValueError('Finalize the native review before delivering its plan')
        pending, last = state['pending'], state['last']
        source = pending or last
        if not source:
            raise ValueError('Native review has no archived draft')
        draft_path = (out / source['plan']).resolve(strict=True)
        if draft_path.parent != out:
            raise ValueError('Archived draft must be inside the native review directory')
        draft = draft_path.read_bytes()
        if sha256(draft) != source['plan_sha256']:
            raise ValueError('Archived plan changed after submission')
        reviewer = REVIEWERS[state['reviewer']]
        settings = state.get('reviewer_settings', {})
        provenance = provenance_lines([
            ('Planner model (supplied)', state.get('planner_model')),
            ('Planner effort (supplied)', state.get('planner_effort')),
            ('Reviewer model (requested)', settings.get('model')),
            ('Reviewer effort (requested)', settings.get('effort')),
        ])
        reported_models = (last or {}).get('reported_models', [])
        reported_ids = [f'`{model}`' for model in reported_models if MODEL_TOKEN.fullmatch(model)]
        if reported_ids:
            provenance += '> Model usage (CLI-reported, latest completed pass): ' + ', '.join(reported_ids) + '\n'
        return draft, f'Independent CLI ({reviewer} reviewer)', status, state['completed'], provenance


def fallback_draft(a, draft_path):
    mode, status, passes = a.review_mode, a.review_status, a.completed_passes
    if mode is None or status is None or passes is None or passes < 0:
        raise ValueError('Specify the actual review mode, status and nonnegative completed passes')
    if mode == 'unreviewed' and (status != INCOMPLETE or passes != 0):
        raise ValueError('An unreviewed draft requires REVIEW INCOMPLETE and zero completed passes')
    if mode == 'self-review' and status not in {SELF_REVIEWED, INCOMPLETE}:
        raise ValueError('A self-review requires SELF-REVIEWED or REVIEW INCOMPLETE')
    if mode != 'self-review' and status == SELF_REVIEWED:
        raise ValueError('SELF-REVIEWED requires self-review mode')
    if status != INCOMPLETE and passes == 0:
        raise ValueError('This review status requires at least one completed pass')
    if mode in {'self-review', 'unreviewed'} and (a.reviewer_model or a.reviewer_effort):
        raise ValueError('Separate reviewer metadata requires an independent reviewer')
    draft = draft_path.read_bytes()
    validate_plan(draft.decode('utf-8'), require_action_payloads=True)
    provenance = provenance_lines([
        ('Planner model (supplied)', a.planner_model),
        ('Planner effort (supplied)', a.planner_effort),
        ('Reviewer model (supplied)', a.reviewer_model),
        ('Reviewer effort (supplied)', a.reviewer_effort),
    ])
    return draft, MODES[mode], status, passes, provenance


def existing_plan(destination):
    try:
        descriptor = os.open(destination, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return None
    except OSError as exc:
        if exc.errno == errno.ELOOP:
            raise ValueError('Plan destination must be a regular file, without a symlink') from None
        raise
    with os.fdopen(descriptor, 'rb') as current:
        mode = os.fstat(current.fileno()).st_mode
        if not stat.S_ISREG(mode):
            raise ValueError('Plan destination must be a regular file, without a symlink')
        return current.read(), stat.S_IMODE(mode)


def install(destination, content, expected_sha256):
    if expected_sha256 is None:
        destination.parent.mkdir(parents=True, exist_ok=True)
    # Serialize cooperating deliveries without leaving a lock file in the repository.
    try:
        directory = os.open(destination.parent, os.O_RDONLY | os.O_DIRECTORY)
    except FileNotFoundError:
        raise ValueError('Plan destination disappeared since the original digest was captured') from None
    try:
        fcntl.flock(directory, fcntl.LOCK_EX)
        previous = existing_plan(destination)
        if previous is not None:
            if previous[0] == content:
                return
            if expected_sha256 is None or sha256(previous[0]) != expected_sha256:
                raise ValueError('Plan destination exists or changed; retain the draft and resolve the conflict')
        elif expected_sha256 is not None:
            raise ValueError('Plan destination disappeared since the original digest was captured')

        descriptor, temporary = tempfile.mkstemp(prefix='.plan-first-', dir=destination.parent)
        try:
            with os.fdopen(descriptor, 'wb') as staged:
                staged.write(content)
                if previous is not None:
                    os.fchmod(staged.fileno(), previous[1])
            if previous is None:
                os.link(temporary, destination)
            else:
                if existing_plan(destination) != previous:
                    raise ValueError('Plan destination changed while staging; retain the draft and resolve the conflict')
                os.replace(temporary, destination)
        finally:
            Path(temporary).unlink(missing_ok=True)
    finally:
        os.close(directory)


def deliver(a):
    destination = a.destination.parent.resolve() / a.destination.name
    if destination.suffix.lower() != '.md' or '.git' in destination.parts:
        raise ValueError('Choose a Markdown destination outside Git metadata')
    if a.replace_sha256 is not None and not re.fullmatch(r'[0-9a-fA-F]{64}', a.replace_sha256):
        raise ValueError('--replace-sha256 must be a 64-digit SHA-256 hex digest')
    if a.out is not None:
        if any(value is not None for value in (
                a.review_mode, a.review_status, a.completed_passes,
                a.planner_model, a.planner_effort, a.reviewer_model, a.reviewer_effort)):
            raise ValueError('Native review metadata comes from the finalized archive')
        out = a.out.resolve()
        if out in destination.parents:
            raise ValueError('Choose a delivery destination outside the private review archive')
        draft, mode, status, passes, provenance = native_draft(out)
    else:
        draft_path = a.draft.resolve(strict=True)
        if destination == draft_path:
            raise ValueError('Plan destination must be separate from the source draft')
        draft, mode, status, passes, provenance = fallback_draft(a, draft_path)

    digest = sha256(draft)
    header = (
        f'> Review mode: {mode}\n'
        f'> Review status: {status}\n'
        f'> Review passes completed: {passes}\n'
        f'{provenance}'
        f'> Draft SHA256: `{digest}`\n'
        '> Implementation and tracker updates require separate authorization.\n\n'
    )
    expected = a.replace_sha256.lower() if a.replace_sha256 is not None else None
    install(destination, header.encode('utf-8') + draft, expected)
    return {'plan': str(destination), 'status': status, 'draft_sha256': digest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--out', type=Path, help='Finalized native review archive')
    source.add_argument('--draft', type=Path, help='Exact plan draft for non-native delivery')
    parser.add_argument('--destination', type=Path, required=True)
    parser.add_argument('--review-mode', choices=MODES)
    parser.add_argument('--review-status', choices=sorted(STATUSES | {SELF_REVIEWED}))
    parser.add_argument('--completed-passes', type=int)
    parser.add_argument('--planner-model', type=model_id, help='Known planner model ID, for --draft only')
    parser.add_argument('--planner-effort', type=effort_id, help='Known planner effort, for --draft only')
    parser.add_argument('--reviewer-model', type=model_id, help='Known independent reviewer model ID, for --draft only')
    parser.add_argument('--reviewer-effort', type=effort_id, help='Known independent reviewer effort, for --draft only')
    parser.add_argument('--replace-sha256', help='Digest of the previously approved file to replace')
    args = parser.parse_args()
    if os.environ.get('PLAN_FIRST_CHILD') or os.environ.get('TICKET_PLANNING_CHILD'):
        parser.error('Recursive reviewer invocation forbidden')
    try:
        print(json.dumps(deliver(args), indent=2))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
