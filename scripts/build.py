'''
Builds the game into a single executable for the system it runs on, with
PyInstaller and packs it in dist/humanity-simulator-<version>-<system>.zip.
The release workflow runs it on Windows, macOS and Linux.

Usage: python scripts/build.py VERSION
'''

import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NAME = 'humanity-simulator'

# Folders the game reads at run time, kept at the same place inside the
# executable (see src/resources.py).
DATA = ('assets', 'scenarios', 'src/locales')

SYSTEMS = {'Windows': 'windows', 'Darwin': 'macos', 'Linux': 'linux'}


def build(version):
    '''
    Builds and packs the game as that version.
    '''
    system = SYSTEMS[platform.system()]
    dist = ROOT / 'dist'
    command = [
        sys.executable,
        '-m',
        'PyInstaller',
        '--noconfirm',
        '--clean',
        '--onefile',
        '--windowed',
        '--name',
        NAME,
        '--paths',
        str(ROOT / 'src'),
        '--distpath',
        str(dist),
        '--workpath',
        str(ROOT / 'build'),
        '--specpath',
        str(ROOT / 'build'),
    ]

    for folder in DATA:
        command += ['--add-data', f'{ROOT / folder}{os.pathsep}{folder}']

    subprocess.run(command + [str(ROOT / 'main.py')], check=True)

    # On macOS the executable is an app, a folder: ditto keeps its links.
    built = dist / (f'{NAME}.app' if system == 'macos' else f'{NAME}.exe' if system == 'windows' else NAME)
    archive = dist / f'{NAME}-{version}-{system}.zip'

    if system == 'macos':
        subprocess.run(['ditto', '-c', '-k', '--keepParent', str(built), str(archive)], check=True)
    else:
        shutil.make_archive(str(archive.with_suffix('')), 'zip', dist, built.name)

    print(archive)


if __name__ == '__main__':
    build(sys.argv[1])
