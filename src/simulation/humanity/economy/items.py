from enum import Enum


class Item(Enum):
    '''
    Everything that can be carried, traded or kept.
    '''

    STONE = 'stone'
    WOOD = 'wood'
    WHEAT = 'wheat'
    WATER = 'water'
    BREAD = 'bread'
    SPEAR = 'spear'
    FLOWER = 'flower'
    FERTILIZER = 'fertilizer'
