#!/usr/bin/env python3
"""Runs one of the data scripts by its name:

    python3 tools/run.py                      lists them all
    python3 tools/run.py w9n . site           runs villages/w9n.py with its arguments

Every script works inside the folder work/, which is not part of the repository.
Only the scripts in tools/pages read or change the website itself."""
import glob
import os
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(os.path.dirname(TOOLS), 'work')


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ('-h', '--help'):
        print(__doc__, '\n')
        for d in sorted(glob.glob(TOOLS + '/*/')):
            names = sorted(os.path.splitext(os.path.basename(f))[0] for f in glob.glob(d + '*.*'))
            print(f'{os.path.basename(d[:-1])}: {" ".join(names)}')
        return
    name = os.path.splitext(sys.argv[1])[0]
    found = glob.glob(f'{TOOLS}/*/{name}.py') + glob.glob(f'{TOOLS}/*/{name}.sh')
    if not found:
        sys.exit(f'There is no script called {name}.')
    for d in ('', '/out/dv/seg', '/out/rd', '/out12/rd', '/out12/old', '/out12/x14', '/au', '/rv', '/lg', '/site/data'):
        os.makedirs(WORK + d, exist_ok=True)
    os.chdir(WORK)
    folders = [d for d in sorted(glob.glob(TOOLS + '/*/')) if '__pycache__' not in d]
    env = dict(os.environ, PYTHONPATH=os.pathsep.join(folders + [os.environ.get('PYTHONPATH', '')]).rstrip(os.pathsep))
    program = 'bash' if found[0].endswith('.sh') else sys.executable
    os.execvpe(program, [program, found[0], *sys.argv[2:]], env)


main()
