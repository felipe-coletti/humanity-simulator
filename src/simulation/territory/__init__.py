'''
Claims, borders and the rules of society about territory.
'''

from simulation.territory.rules import attached_source, claimable_source, may_buy, may_claim, may_extend, may_gather
from simulation.territory.territory import CLAIM_SIZE, Territories, Territory

__all__ = [
    'CLAIM_SIZE',
    'Territories',
    'Territory',
    'attached_source',
    'claimable_source',
    'may_buy',
    'may_claim',
    'may_extend',
    'may_gather'
]
