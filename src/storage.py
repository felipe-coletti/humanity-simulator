'''
Where the player's things are kept: saved games, custom maps and
settings, in a folder of the player's own (see data_dir), apart from the
game's files. The maps that come with the game stay in scenarios/.

A saved game holds the whole state of the world and its history, so a
game continues exactly where it was left and tells the same story. It is
written with pickle: a save runs code when it is opened, so a save made
by someone else should not be opened. A save from another version of the
game may not open, and is listed as such.
'''

import os
import pickle
import sys
import time
from pathlib import Path


# Saved games and custom maps kept, each.
LIMIT = 10

# Raised whenever the state of a world changes shape, so older saves are
# told apart instead of opening wrong. tests/test_save_shape.py fails
# when the shape changes and this does not: see scripts/save_shape.py.
SAVE_VERSION = 6

APP_NAME = 'humanity-simulator'


class LimitReachedError(Exception):
    '''
    No room for another file of that kind.
    '''

    pass


def data_dir():
    '''
    The player's folder for the game: HUMANITY_SIMULATOR_DATA if set, or
    the system's place for application data.
    '''
    override = os.environ.get('HUMANITY_SIMULATOR_DATA')

    if override:
        base = Path(override)
    elif sys.platform == 'win32':
        base = Path(os.environ.get('APPDATA', Path.home())) / APP_NAME
    elif sys.platform == 'darwin':
        base = Path.home() / 'Library' / 'Application Support' / APP_NAME
    else:
        base = Path(os.environ.get('XDG_DATA_HOME', Path.home() / '.local' / 'share')) / APP_NAME

    base.mkdir(parents=True, exist_ok=True)

    return base


def _folder(name):
    folder = data_dir() / name
    folder.mkdir(parents=True, exist_ok=True)

    return folder


def maps_dir():
    '''
    The folder of the player's maps.
    '''
    return _folder('maps')


def saves_dir():
    '''
    The folder of the saved games.
    '''
    return _folder('saves')


def custom_maps():
    '''
    The player's maps, by name.
    '''
    return sorted(maps_dir().glob('*.json'), key=lambda path: path.stem)


def room_for(folder, name, suffix):
    '''
    Whether a file of that name can be written: it replaces one of the
    same name, or the folder holds fewer than LIMIT.
    '''
    existing = list(folder.glob(f'*{suffix}'))

    return any(path.stem == name for path in existing) or len(existing) < LIMIT


class Save:
    '''
    A saved game as listed: its name, the world's time, when it was
    saved, and whether this version of the game can open it.
    '''

    def __init__(self, path):
        self.path = path
        self.name = path.stem

        try:
            with path.open('rb') as file:
                header = pickle.load(file)

            self.time = header['time']
            self.saved_at = header['saved_at']
            self.label = header['label']
            self.readable = header['version'] == SAVE_VERSION
        except UNREADABLE:
            self.time, self.saved_at, self.label, self.readable = 0.0, path.stat().st_mtime, self.name, False


def saves():
    '''
    The saved games, the latest first.
    '''
    return sorted((Save(path) for path in saves_dir().glob('*.save')), key=lambda save: -save.saved_at)


def save_game(name, world, history, label):
    '''
    Writes a saved game. Raises LimitReachedError, writing nothing, when LIMIT
    are kept and none has the name.
    '''
    folder = saves_dir()

    if not room_for(folder, name, '.save'):
        raise LimitReachedError(name)

    header = {'version': SAVE_VERSION, 'time': world.time, 'saved_at': time.time(), 'label': label}
    path = folder / f'{name}.save'
    partial = path.with_suffix('.partial')

    # Written aside first, so a failed write keeps the old save.
    with partial.open('wb') as file:
        pickle.dump(header, file, protocol=pickle.HIGHEST_PROTOCOL)
        pickle.dump((world, history), file, protocol=pickle.HIGHEST_PROTOCOL)

    partial.replace(path)

    return path


# What reading a save that is broken, cut short or from another version of
# the game can raise.
UNREADABLE = (
    OSError,
    EOFError,
    pickle.UnpicklingError,
    AttributeError,
    ImportError,
    IndexError,
    KeyError,
    TypeError,
    ValueError,
)


def load_game(path):
    '''
    The world and history of a saved game.
    '''
    with Path(path).open('rb') as file:
        header = pickle.load(file)

        if header['version'] != SAVE_VERSION:
            raise ValueError('saved by another version of the game')

        return pickle.load(file)


def delete(path):
    '''
    Deletes a saved game or map.
    '''
    Path(path).unlink(missing_ok=True)


# Settings: the window, sound volumes and language, kept in settings.json
# in the player's folder.

WINDOW_SIZES = ((960, 640), (1280, 720), (1600, 900), (1920, 1080))

# The languages offered, by code, each in its own name.
LANGUAGES = {'en': 'English', 'pt': 'Português', 'es': 'Español'}

DEFAULT_SETTINGS = {
    'fullscreen': False,
    'window': list(WINDOW_SIZES[0]),
    'volume': 1.0,
    'effects': 1.0,
    'music': 1.0,
    'music_on': True,
    'language': 'en',
}


def load_settings():
    '''
    The saved settings, with the defaults for anything missing or not
    understood.
    '''
    import json

    settings = dict(DEFAULT_SETTINGS)

    try:
        saved = json.loads((data_dir() / 'settings.json').read_text())
    except (OSError, ValueError):
        return settings

    for key, default in DEFAULT_SETTINGS.items():
        if key in saved and isinstance(saved[key], type(default)):
            settings[key] = saved[key]

    if tuple(settings['window']) not in WINDOW_SIZES:
        settings['window'] = list(WINDOW_SIZES[0])

    if settings['language'] not in LANGUAGES:
        settings['language'] = 'en'

    for key in ('volume', 'effects', 'music'):
        settings[key] = min(1.0, max(0.0, float(settings[key])))

    return settings


def save_settings(settings):
    '''
    Writes the settings.
    '''
    import json

    (data_dir() / 'settings.json').write_text(json.dumps(settings, indent=1) + '\n')
