'''
Claims, borders and the rules of society about territory.
'''

from simulation.humanity.territory.rules import (
    attached_source,
    claimable_source,
    may_buy,
    may_claim,
    may_extend,
    may_gather,
)
from simulation.humanity.territory.territory import CLAIM_SIZE, Territories, Territory


__all__ = [
    'CLAIM_SIZE',
    'Territories',
    'Territory',
    'attached_source',
    'claimable_source',
    'may_buy',
    'may_claim',
    'may_extend',
    'may_gather',
]
