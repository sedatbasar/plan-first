"""Check the small, provider-independent PlanFirst Markdown structure.

This deliberately does not judge evidence, semantic completeness, or approvals.
"""
import re

ACTION_SECTION = 'Recommended Ticket Actions'
RELATED_WORK_SECTION = 'Dependencies & Related Work'
SECTIONS = (
    'Executive Summary', 'Ticket Assessment', ACTION_SECTION,
    RELATED_WORK_SECTION, 'Scope', 'Technical Approach',
    'Implementation Plan', 'Verification Matrix', 'Risks & Open Decisions',
    'Review Summary', 'Definition of Done',
)
FIELDS = {
    'Implementation readiness': {'READY', 'READY WITH CONDITIONS', 'BLOCKED',
                                 'NEEDS CLARIFICATION', 'RECONSIDER'},
    'Plan detail': {'LIGHTWEIGHT', 'STANDARD', 'DETAILED'},
    'Complexity': {'LOW', 'MEDIUM', 'HIGH', 'UNKNOWN'},
    'Risk level': {'LOW', 'MEDIUM', 'HIGH', 'UNKNOWN'},
}
ACTION_COLUMNS = ('ID', 'Action', 'Target', 'Priority / trigger',
                  'Dependencies', 'Evidence / reason', 'Status')
DEPENDENCY_ACTIONS = {'ADD_BLOCKED_BY', 'REMOVE_BLOCKED_BY'}
ACTION_TYPES = {
    'EDIT_TICKET', 'CREATE_SUB_ISSUE', 'CREATE_FOLLOW_UP', 'LINK_EXISTING',
    'LINK_SUB_ISSUE', 'COMMENT', 'UPDATE_WORKFLOW', 'NO_CHANGE',
} | DEPENDENCY_ACTIONS
ACTION_STATUSES = {'PROPOSED', 'ALREADY EXISTS', 'NOT NEEDED', 'SUPERSEDED'}
ACTION_ID = re.compile(r'T(?:0[1-9]|[1-9][0-9]+)')
FENCE = re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')


def closes_fence(marker, fence):
    return marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip()


def action_parts(lines):
    """Keep action section prose separate from literal fenced payloads."""
    parts, fence = [], None
    for line in lines:
        marker = FENCE.match(line)
        if fence:
            if closes_fence(marker, fence):
                fence = None
            else:
                parts[-1].append(line.strip())
        elif marker:
            fence = marker[1]
            parts.append([])
        else:
            parts.append(line.rstrip())
    return parts


def table_cells(line):
    if not isinstance(line, str) or not (line.startswith('|') and line.endswith('|')):
        return ()
    return tuple(cell.strip() for cell in re.split(r'(?<!\\)\|', line[1:-1]))


def has_action_value(value):
    return (bool(value) and value not in {'...', '…', '[reason]', '[missing evidence]'}
            and not re.fullmatch(r'\{\{.*\}\}', value))


def read_action_rows(parts):
    headers = [index for index, part in enumerate(parts) if table_cells(part) == ACTION_COLUMNS]
    if len(headers) != 1:
        raise ValueError('Plan format: give one ticket action table or a standalone no-action rationale')
    index = headers[0]
    separator = table_cells(parts[index + 1]) if index + 1 < len(parts) else ()
    if len(separator) != len(ACTION_COLUMNS) or any(not re.fullmatch(r':?-{3,}:?', cell) for cell in separator):
        raise ValueError('Plan format: ticket action table needs a Markdown separator row')
    actions = {}
    for part in parts[index + 2:]:
        if not isinstance(part, str) or not part.startswith('|'):
            break
        cells = table_cells(part)
        if len(cells) != len(ACTION_COLUMNS) or not all(has_action_value(cell) for cell in cells):
            raise ValueError('Plan format: fill every field in each ticket action row')
        action_id, action_type, *_, status = cells
        if not ACTION_ID.fullmatch(action_id) or action_id in actions:
            raise ValueError(f'Plan format: invalid or duplicate ticket action ID: {action_id}')
        if action_type not in ACTION_TYPES:
            raise ValueError(f'Plan format: unknown ticket action type for {action_id}: {action_type}')
        if status not in ACTION_STATUSES:
            raise ValueError(f'Plan format: invalid ticket action status for {action_id}: {status}')
        actions[action_id] = (action_type, status)
    if not actions:
        raise ValueError('Plan format: ticket action table needs at least one action row')
    table_end = index + 2 + len(actions)
    outside_table = parts[:index] + parts[table_end:]
    if any(isinstance(part, str) and re.match(r'^(?:\|\s*)?T[0-9]+\s*\|', part)
           for part in outside_table):
        raise ValueError('Plan format: keep all ticket action rows together in the action table')
    return actions


def validate_action_payloads(lines):
    parts = action_parts(lines)
    nonblank = [part for part in parts if part != '']
    if len(nonblank) == 1 and isinstance(nonblank[0], str):
        rationale = re.fullmatch(r'(?:None|Not applicable|Unknown) - (.+)', nonblank[0])
        if rationale and has_action_value(rationale[1].strip()):
            return
    actions = read_action_rows(parts)
    payloads = {}
    for index, part in enumerate(nonblank):
        if not isinstance(part, str):
            continue
        heading = re.fullmatch(r'### (T[0-9]+) - Exact payload', part)
        if not heading:
            continue
        action_id = heading[1]
        if action_id not in actions or action_id in payloads:
            raise ValueError(f'Plan format: unmatched or duplicate payload for {action_id}')
        payload = nonblank[index + 1] if index + 1 < len(nonblank) else None
        if not isinstance(payload, list) or not any(has_action_value(line) for line in payload):
            raise ValueError(f'Plan format: {action_id} needs a nonempty fenced payload')
        payloads[action_id] = payload
    for action_id, (action_type, status) in actions.items():
        if status != 'PROPOSED':
            continue
        if action_id not in payloads:
            raise ValueError(f'Plan format: missing ### {action_id} - Exact payload')
        if action_type in DEPENDENCY_ACTIONS:
            for label in ('Blocked issue', 'Prerequisite issue', 'Unblock condition'):
                prefix = label + ':'
                values = [line[len(prefix):].strip() for line in payloads[action_id] if line.startswith(prefix)]
                if len(values) != 1 or not has_action_value(values[0]):
                    raise ValueError(f'Plan format: {action_id} needs exactly one nonempty {prefix} field')


def validate_plan(text, *, require_action_payloads=False):
    """Check the plan structure and, when enabled, its proposed action payloads."""
    lines = text.strip().splitlines()
    if not lines or not re.fullmatch(r'#\s+\S.*', lines[0]):
        raise ValueError('Plan format: begin with a nonempty H1 title')
    sections, body, fence = [], {}, None
    section_starts = {}
    summary_labels = []
    current = None
    for index, line in enumerate(lines[1:], start=1):
        marker = FENCE.match(line)
        if fence:
            if closes_fence(marker, fence):
                fence = None
            elif current and line.strip():
                body[current].append(line)
            continue
        if marker:
            fence = marker[1]
            continue
        heading = re.fullmatch(r'##\s+(.+?)\s*', line)
        if heading:
            current = heading[1]
            sections.append(current)
            section_starts[current] = index
            body[current] = []
        elif re.match(r'^#\s+', line):
            raise ValueError('Plan format: only one top-level H1 title is allowed')
        elif current and line.strip():
            body[current].append(line)
            if current == SECTIONS[0]:
                summary_labels.append(line)
    if fence:
        raise ValueError('Plan format: unclosed fenced block')
    if sections != list(SECTIONS):
        raise ValueError('Plan format: expected H2 headings in this order: ' + '; '.join(SECTIONS))
    for section in SECTIONS:
        if not body[section]:
            raise ValueError(f'Plan format: empty section {section}; explain none/unknown if appropriate')
    for key, allowed in FIELDS.items():
        values = [line[len(f'- {key}: '):].strip() for line in summary_labels
                  if line.startswith(f'- {key}: ')]
        if len(values) != 1 or values[0] not in allowed:
            raise ValueError(f'Plan format: use exactly one "- {key}: VALUE" in Executive Summary; allowed: {", ".join(sorted(allowed))}')
    if require_action_payloads:
        validate_action_payloads(lines[section_starts[ACTION_SECTION] + 1:section_starts[RELATED_WORK_SECTION]])
