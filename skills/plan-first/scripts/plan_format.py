"""Check the small, provider-independent PlanFirst Markdown structure.

This deliberately does not judge evidence, semantic completeness, or approvals.
"""
import re

SECTIONS = (
    'Executive Summary', 'Ticket Assessment', 'Recommended Ticket Actions',
    'Dependencies & Related Work', 'Scope', 'Technical Approach',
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


def validate_plan(text):
    """Reject missing/misordered sections and invalid summary labels."""
    lines = text.strip().splitlines()
    if not lines or not re.fullmatch(r'#\s+\S.*', lines[0]):
        raise ValueError('Plan format: begin with a nonempty H1 title')
    sections, body, fence = [], {}, None
    summary_labels = []
    current = None
    for line in lines[1:]:
        marker = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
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
