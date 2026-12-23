from enum import Enum


class Terrain(Enum):
    GRASS = 'grass'
    DIRT = 'dirt'
    WATER = 'water'

    @property
    def walkable(self):
        return self is not Terrain.WATER
