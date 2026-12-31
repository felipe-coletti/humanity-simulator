'''
Runs the tests, a test file per process, as many at a time as there are
processors (or --jobs). The same tests as python -m unittest, in less
time: a few of them run long worlds, and these no longer wait for one
another.

Usage: python3 scripts/test.py [--jobs N] [-v]
'''

import argparse
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def run(module, verbose):
    '''
    Runs one test module and returns its name, exit code, test count, output and seconds.
    '''
    start = time.time()
    command = [sys.executable, '-m', 'unittest', module] + (['-v'] if verbose else [])
    env = dict(os.environ, SDL_VIDEODRIVER=os.environ.get('SDL_VIDEODRIVER', 'dummy'))
    done = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
    ran = re.search(r'^Ran (\d+) test', done.stderr, re.MULTILINE)

    return module, done.returncode, int(ran.group(1)) if ran else 0, done.stderr, time.time() - start


def main(argv=None):
    '''
    Runs every test module, one per processor at a time.
    '''
    parser = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    parser.add_argument('--jobs', type=int, default=os.cpu_count() or 1)
    parser.add_argument('-v', '--verbose', action='store_true')
    args = parser.parse_args(argv)

    modules = sorted(f'tests.{path.stem}' for path in (ROOT / 'tests').glob('test_*.py'))
    start = time.time()

    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        results = list(pool.map(lambda module: run(module, args.verbose), modules))

    failed = [result for result in results if result[1] != 0]

    for module, _, _, output, _ in results:
        if args.verbose or module in {result[0] for result in failed}:
            print(f'== {module}\n{output}')

    total = sum(result[2] for result in results)
    print(f'Ran {total} tests in {len(modules)} files in {time.time() - start:.1f}s')

    if failed:
        print('FAILED: ' + ', '.join(result[0] for result in failed))
        return 1

    print('OK')

    return 0


if __name__ == '__main__':
    sys.exit(main())
