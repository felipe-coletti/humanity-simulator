from enum import Enum


class Terrain(Enum):
    '''
    What a tile is made of.
    '''

    GRASS = 'grass'
    DIRT = 'dirt'
    WATER = 'water'

    @property
    def walkable(self):
        '''
        Whether humans can walk on it.
        '''
        return self is not Terrain.WATER
