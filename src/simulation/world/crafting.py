'''
Laws of the world for making things: what goes in, what comes out and
how long it takes. Anyone holding the inputs can make the product,
wherever they are.
'''

from dataclasses import dataclass

from simulation.humanity.economy.items import Item


@dataclass(frozen=True)
class Recipe:
    '''
    What making an item takes, and how long.
    '''

    inputs: dict
    seconds: float


RECIPES = {
    Item.SPEAR: Recipe(inputs={Item.STONE: 1, Item.WOOD: 1}, seconds=5.0),
    Item.BREAD: Recipe(inputs={Item.WHEAT: 1, Item.WATER: 1}, seconds=3.0),
    Item.FERTILIZER: Recipe(inputs={Item.FLOWER: 2}, seconds=3.0),
}


def can_craft(inventory, item):
    '''
    Whether the inventory holds what the item takes.
    '''
    return all(inventory.has(input, amount) for input, amount in RECIPES[item].inputs.items())


def craft(inventory, item):
    '''
    Turns the inputs into one unit of the product. Returns False, and
    changes nothing, if an input is missing. The product always fits:
    every recipe takes more units than it gives.
    '''
    if not can_craft(inventory, item):
        return False

    for input, amount in RECIPES[item].inputs.items():
        inventory.remove(input, amount)

    inventory.add(item, 1)

    return True
