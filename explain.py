"""Finds known messages in an OpenCore log or in text copied from the screen."""
import re
from rules import MARKS, RULES, STAGES

_rules = [(re.compile(p.replace(' ', r'\s+'), re.I), stage, means, todo) for p, stage, means, todo in RULES]
_marks = [(re.compile(p.replace(' ', r'\s+'), re.I), stage) for p, stage in MARKS]
# these lines also appear in a start that works, so they count only when they are near the end
_passing = re.compile(r'EXITBS|PCI configuration|gIOScreenLock|slide values|MAT support|ramrod|CS_RUNTIME', re.I)


def read(data):
    """OpenCore logs are padded with zero bytes; Windows tools may save UTF-16."""
    if data[:2] in (b'\xff\xfe', b'\xfe\xff'):
        return data.decode('utf-16', 'replace')
    return data.replace(b'\0', b'').decode('utf-8-sig', 'replace')


def explain(text, tail=12):
    """Returns (stage reached or None, last line, findings). A finding: (line number, line, stage, meaning, steps, sure)."""
    lines = [x.rstrip() for x in text.splitlines()]
    full = [i for i, x in enumerate(lines) if x.strip()]
    if not full:
        return None, '', []
    end, stage, found, seen = full[-1], None, [], set()
    near = set(full[-tail:])
    for i in full:
        for p, s in _marks:
            if p.search(lines[i]):
                stage = s if stage is None else max(stage, s)
        for n, (p, s, means, todo) in enumerate(_rules):
            if n not in seen and p.search(lines[i]):
                weak = bool(_passing.search(p.pattern))
                last = max(j for j in full if p.search(lines[j]))
                if weak and last not in near:
                    continue
                seen.add(n)
                found.append((last + 1, lines[last].strip(), s, means, todo, not weak))
    found.sort(key=lambda f: (not f[5], -f[0]))
    return stage, lines[end].strip(), found


def stage_name(s):
    return f'{STAGES[s]} (step {s + 1} of {len(STAGES)})'
