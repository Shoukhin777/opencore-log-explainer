#!/usr/bin/env python3
"""Explains where a Hackintosh start stopped, and what to try. Give it an OpenCore log or the last lines on the screen."""
import argparse
import json
import sys
from pathlib import Path
import explain as X


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument('log', nargs='?', help='an opencore-....txt file; - reads from the keyboard')
    a.add_argument('-t', '--text', help='a line that you see on the screen')
    a.add_argument('--json', action='store_true')
    o = a.parse_args(argv)
    if bool(o.log) == bool(o.text):
        a.error('give either a log file or --text')
    if o.text:
        text = o.text
    elif o.log == '-':
        text = sys.stdin.read()
    else:
        try:
            text = X.read(Path(o.log).read_bytes())
        except OSError as e:
            sys.exit(f'Cannot read {o.log}: {e.strerror}')
    stage, last, found = X.explain(text)
    if not last:
        sys.exit('There is no text in it. A log of zero bytes means that OpenCore could not write to the disk.')
    if o.json:
        print(json.dumps({'stage': None if stage is None else X.STAGES[stage], 'last_line': last, 'findings': [dict(zip(('line', 'text', 'stage', 'meaning', 'steps', 'sure'), (*f[:2], X.STAGES[f[2]], *f[3:]))) for f in found]}, indent=2))
        return 0 if found else 1
    print(f'Reached: {X.stage_name(stage) if stage is not None else "not clear from this text"}\nLast line: {last[:160]}\n')
    for line, t, s, means, todo, sure in found:
        print(f'{"Found" if sure else "Possible"}, line {line}: {t[:160]}\n  {means}')
        print('\n'.join(f'  {i}. {x}' for i, x in enumerate(todo, 1)) + '\n')
    if not found:
        print('No known message. Use the DEBUG build of OpenCore with Misc > Debug > Target 67, and add -v debug=0x100 keepsyms=1 to the boot arguments. Then try again with the new log or the last lines on the screen.')
    return 0 if found else 1


if __name__ == '__main__':
    sys.exit(main())
