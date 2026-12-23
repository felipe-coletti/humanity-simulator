from pathlib import Path

SCREEN_WIDTH = 960
SCREEN_HEIGHT = 640
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
SCREEN_TITLE = 'Humanity Simulator'

BACKGROUND_COLOR = (20, 22, 26)
TEXT_COLOR = (235, 235, 225)

FPS = 60

# Upper limit for dt (in seconds) to avoid huge jumps when the game
# stalls for a moment (e.g. while dragging the window).
MAX_DT = 0.05

# Size of a tile in the sprites, in pixels.
TILE_SIZE = 16

# World size, in tiles.
WORLD_WIDTH = 80
WORLD_HEIGHT = 60

# Humans placed when a world is generated.
HUMAN_COUNT = 12

# None picks a random seed on every start.
WORLD_SEED = None

# Scenarios: a seed and changes to its map, one JSON file each (see
# simulation/world/scenario.py).
SCENARIOS_DIR = Path(__file__).resolve().parent.parent / 'scenarios'

# Integer zoom keeps pixel art sharp (nearest neighbor scaling).
ZOOM_DEFAULT = 3
ZOOM_MIN = 1
ZOOM_MAX = 6

# Observer speed, in tiles per second. Shift multiplies it.
OBSERVER_SPEED = 10
OBSERVER_FAST_MULTIPLIER = 3

# Water animation: horizontal spritesheet, all tiles in sync.
WATER_FRAMES = 16
WATER_FRAME_MS = 200
