'''
The game's sound: effects for the menus, for the history's milestones
and the humans' work on screen, the rain and the wind, and the music.
Everything is made in code (see synth). Without a sound device the game
runs silent.
'''

import math
import threading

import pygame

from audio.music import MENU_TEMPO, SeedMusic, menu_phrase
from audio.synth import RATE, mix, noise, note_frequency, to_bytes, tone


# Channels kept for the music: bass, pad and lead.
MUSIC_CHANNELS = 3
CHANNELS = 24

# Seconds between two sounds of the humans' work, so a crowd does not
# turn into noise.
WORK_GAP = 0.15

# How loud each instrument plays, before the music's volume.
INSTRUMENTS = {
    'bass': dict(wave='triangle', volume=0.32, attack=0.01, release=0.15),
    'pad': dict(wave='sine', volume=0.10, attack=0.6, release=0.8),
    'lead': dict(wave='square', volume=0.10, attack=0.01, release=0.2, duty=0.25, decay=1.2),
}

# How loud the rain and the wind are, before the effects' volume.
RAIN_LEVEL = 0.5
WIND_LEVEL = 0.35


def _effects():
    '''
    Every effect, as samples.
    '''
    n = note_frequency

    return {
        'move': tone(880, 0.035, volume=0.18, release=0.02),
        'choose': mix(tone(660, 0.05, volume=0.2), (0.05, tone(990, 0.07, volume=0.2))),
        'back': mix(tone(990, 0.05, volume=0.2), (0.05, tone(660, 0.07, volume=0.2))),
        'birth': mix(
            *[(i * 0.08, tone(n(midi), 0.1, wave='triangle', volume=0.35)) for i, midi in enumerate((84, 88, 91))]
        ),
        'death': tone(330, 0.45, volume=0.2, slide=0.5, release=0.2, decay=2.0),
        'claim': mix(
            tone(n(79), 0.1, wave='triangle', volume=0.35),
            (0.1, tone(n(84), 0.1, wave='triangle', volume=0.35)),
            (0.2, tone(n(88), 0.3, wave='triangle', volume=0.35, release=0.15)),
        ),
        'conflict': mix(noise(0.18, volume=0.35, decay=12, seed=1), tone(110, 0.22, volume=0.25, slide=0.7)),
        'owner': mix(tone(n(57), 0.14, volume=0.22), (0.15, tone(n(52), 0.25, volume=0.22, release=0.12))),
        'built': mix(*[(i * 0.12, noise(0.05, volume=0.5, smooth=0.6, decay=40, seed=2 + i)) for i in range(3)]),
        'wheat': noise(0.14, volume=0.18, smooth=0.3, attack=0.03, release=0.08, seed=10),
        'wood': mix(tone(140, 0.07, volume=0.3, decay=30), noise(0.05, volume=0.25, smooth=0.5, decay=50, seed=11)),
        'stone': mix(noise(0.04, volume=0.3, decay=60, seed=12), tone(1200, 0.025, volume=0.12)),
        'water': tone(500, 0.1, wave='sine', volume=0.3, slide=1.8, release=0.04),
        'flower': tone(1320, 0.06, wave='sine', volume=0.15),
    }


def _loop(seconds, smooth, volume, seed, wobble=0.0):
    '''
    A noise loop; wobble swells it slowly, like wind.
    '''
    samples = noise(seconds, volume=volume, smooth=smooth, attack=0.0001, release=0.0001, seed=seed)

    if wobble:
        n = len(samples)
        samples = [s * (1 - wobble + wobble * math.sin(2 * math.pi * i / n) ** 2) for i, s in enumerate(samples)]

    return samples


# Milestones heard when the human they are about is on screen, and the
# field of the event naming that human.
EVENT_SOUNDS = {
    'birth': ('birth', 'mother'),
    'death': ('death', 'human'),
    'claim': ('claim', 'ruler'),
    'conflict': ('conflict', 'challenger'),
    'owner changed': ('owner', 'after'),
    'built': ('built', 'ruler'),
}

WORK_SOUNDS = {'wheat': 'wheat', 'wood': 'wood', 'stone': 'stone', 'water': 'water', 'flower': 'flower'}


class Sequencer:
    '''
    Plays notes on the music's channels as their time comes. Notes are
    made the first time they are needed, aside from the game, so a note
    not made in time is skipped rather than holding the game up.
    '''

    def __init__(self, channels, phrases, tempo):
        self.channels = channels
        self.phrases = phrases
        self.beat = 60 / tempo
        self.time = 0.0
        self.notes = []
        self.end = 0.0
        self.cache = {}
        self.lock = threading.Lock()

        # The music starts once its first phrase is made.
        self.ready = threading.Event()
        self._queue()

    def _queue(self):
        beats, notes = self.phrases()
        offset = self.end

        for start, length, midi, instrument in notes:
            self.notes.append((offset + start * self.beat, length * self.beat, midi, instrument))

        self.notes.sort()
        self.end += beats * self.beat
        threading.Thread(target=self._make, args=(list(self.notes),), daemon=True).start()

    def _make(self, notes):
        for _, length, midi, instrument in notes:
            key = (instrument, midi, round(length, 2))

            with self.lock:
                if key in self.cache:
                    continue

            samples = tone(note_frequency(midi), length + INSTRUMENTS[instrument]['release'], **INSTRUMENTS[instrument])

            # The mixer can close under it, as the game quits.
            try:
                sound = pygame.mixer.Sound(buffer=to_bytes(samples))
            except pygame.error:
                return

            with self.lock:
                self.cache[key] = sound

        self.ready.set()

    def update(self, dt, volume):
        '''
        Queues the next phrase in time and follows the volume.
        '''
        if not self.ready.is_set():
            return

        self.time += dt

        if self.time > self.end - 4 * self.beat * 4:
            self._queue()

        while self.notes and self.notes[0][0] <= self.time:
            _, length, midi, instrument = self.notes.pop(0)

            with self.lock:
                sound = self.cache.get((instrument, midi, round(length, 2)))

            if sound is not None and volume > 0:
                channel = self.channels[('bass', 'pad', 'lead').index(instrument)]
                channel.set_volume(volume)
                channel.play(sound)

    def stop(self):
        '''
        Silences the track.
        '''
        for channel in self.channels:
            channel.stop()


class Audio:
    '''
    The game's sound: effects, ambience and music, made at start.
    '''

    def __init__(self):
        try:
            # pygame.init may have opened the mixer in a format of its
            # own; the sounds are made in this one.
            if pygame.mixer.get_init() not in (None, (RATE, -16, 1)):
                pygame.mixer.quit()

            pygame.mixer.init(RATE, -16, 1, 512)
            self.enabled = pygame.mixer.get_init() == (RATE, -16, 1)
        except pygame.error:
            self.enabled = False

        self.settings = None
        self.music = None
        self.playing = None
        self.read = 0
        self.watched = None
        self.working = {}
        self.last_work = 0.0
        self.clock = 0.0

        # Whether the rain and the wind are meant to be heard.
        self.ambient = {}

        if not self.enabled:
            return

        pygame.mixer.set_num_channels(CHANNELS)
        pygame.mixer.set_reserved(MUSIC_CHANNELS + 2)
        self.music_channels = [pygame.mixer.Channel(i) for i in range(MUSIC_CHANNELS)]
        self.rain_channel = pygame.mixer.Channel(MUSIC_CHANNELS)
        self.wind_channel = pygame.mixer.Channel(MUSIC_CHANNELS + 1)
        self.effects = {name: pygame.mixer.Sound(buffer=to_bytes(samples)) for name, samples in _effects().items()}
        self.rain = pygame.mixer.Sound(buffer=to_bytes(_loop(3.0, 0.5, RAIN_LEVEL, seed=20)))
        self.wind = pygame.mixer.Sound(buffer=to_bytes(_loop(8.0, 0.97, WIND_LEVEL, seed=21, wobble=0.6)))

    def apply(self, settings):
        '''
        Takes the volumes from the settings.
        '''
        self.settings = settings

    def _level(self, kind):
        settings = self.settings

        if settings is None:
            return 1.0

        if kind == 'music':
            return settings['volume'] * settings['music'] * settings['music_on']

        return settings['volume'] * settings['effects']

    def play(self, name):
        '''
        Plays an effect at the effects volume.
        '''
        if self.enabled and name in self.effects:
            level = self._level('effects')

            if level > 0:
                channel = self.effects[name].play()

                if channel is not None:
                    channel.set_volume(level)

    def play_music(self, which):
        '''
        'menu' for the menu's track, or a world's seed for its music.
        '''
        if not self.enabled or self.playing == which:
            return

        if self.music is not None:
            self.music.stop()

        self.playing = which

        if which == 'menu':
            self.music = Sequencer(self.music_channels, menu_phrase, MENU_TEMPO)
        else:
            composer = SeedMusic(which)
            self.music = Sequencer(self.music_channels, composer.phrase, composer.tempo)

    def update(self, dt):
        '''
        Advances the music and the ambience.
        '''
        if not self.enabled:
            return

        self.clock += dt

        if self.music is not None:
            self.music.update(dt, self._level('music'))

    def ambience(self, raining, outdoors):
        '''
        The rain while it rains, and the wind in a world.
        '''
        if not self.enabled:
            return

        for name, channel, sound, on in (
            ('rain', self.rain_channel, self.rain, raining and outdoors),
            ('wind', self.wind_channel, self.wind, outdoors),
        ):
            # Only on a change: a fade asked again every frame would
            # never end.
            if on != self.ambient.get(name, False):
                self.ambient[name] = on

                if on:
                    channel.play(sound, loops=-1, fade_ms=600)
                else:
                    channel.fadeout(600)

            channel.set_volume(self._level('effects'))

    def follow(self, world, camera):
        '''
        The milestones and the work of the humans on screen, since the
        last call.
        '''
        if not self.enabled:
            return

        if self.watched is not world:
            self.watched = world
            self.read = len(world.events)
            self.working = {}

        left, top, right, bottom = camera.visible_tiles()

        def seen(id):
            human = next((h for h in world.humans if h.id == id), None) if id is not None else None
            return human is not None and left <= human.tile[0] <= right and top <= human.tile[1] <= bottom

        for event in world.events.since(self.read):
            sound = EVENT_SOUNDS.get(event.kind.value)

            if sound is not None and seen(event.data.get(sound[1])):
                self.play(sound[0])

        self.read = len(world.events)

        for human in world.humans:
            working = human.alive and human.working and human.goal.value == 'gather' and human.target_item is not None
            started = working and not self.working.get(human.id)
            self.working[human.id] = working

            if started and self.clock - self.last_work >= WORK_GAP and seen(human.id):
                name = WORK_SOUNDS.get(human.target_item.value)

                if name:
                    self.play(name)
                    self.last_work = self.clock
