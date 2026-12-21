'''
Items and inventories. Barter and prices (first imposed by force) come
later: see the prototype scope in design/README.md.
'''

from simulation.economy.inventory import CARRY_CAPACITY, Inventory
from simulation.economy.items import Item

__all__ = ['CARRY_CAPACITY', 'Inventory', 'Item']
