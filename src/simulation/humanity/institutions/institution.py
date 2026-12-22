from dataclasses import dataclass

from simulation.humanity.economy.prices import CLAIMABLE


@dataclass
class Institution:
    '''
    The first impartial system: the value of a resource depends on how
    scarce it is, never on who owns it. It does not make society equal:
    the rulers keep their territories.
    '''

    # Seconds of simulated time when it was founded.
    founded_at: float

    # Rulers who founded it.
    founders: tuple


def should_found(world):
    '''
    The rulers found it once all four fundamental resources are ruled.
    Once founded, it lasts, even if a ruler dies.
    '''
    return world.institution is None and all(world.territories.ruled(item) for item in CLAIMABLE)
