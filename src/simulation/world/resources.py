from dataclasses import dataclass
from enum import Enum


class ResourceKind(Enum):
    '''
    Kinds of resource on the map.
    '''

    STONE = 'stone'
    TREE = 'tree'
    WHEAT = 'wheat'
    FLOWER = 'flower'


@dataclass(frozen=True)
class Growth:
    '''
    How a resource grows back after a harvest.
    '''

    # Number of stages, the last one being mature (ready to harvest).
    stages: int

    # Seconds the resource spends in each stage before the next one.
    seconds_per_stage: float


# Resources that grow. The number of stages must match the number of
# frames in the resource's spritesheet.
GROWTH = {
    ResourceKind.TREE: Growth(stages=6, seconds_per_stage=30),
    ResourceKind.WHEAT: Growth(stages=3, seconds_per_stage=20),
}


# Finite resources: units a deposit holds when it appears. Resources
# not listed here never run out.
DEPOSITS = {ResourceKind.STONE: 8, ResourceKind.FLOWER: 1}


@dataclass
class ResourceNode:
    '''
    A resource on a tile and its stage of growth.
    '''

    kind: ResourceKind
    x: int
    y: int
    stage: int = 0

    # Seconds already spent in the current stage.
    growth_time: float = 0.0

    # Units left in a finite deposit; None for resources that never run
    # out.
    remaining: int | None = None

    # How many times faster than normal it grows.
    growth_rate: float = 1.0

    # Planted with fertilizer, until its harvest.
    fertilized: bool = False

    def __post_init__(self):
        if self.remaining is None:
            self.remaining = DEPOSITS.get(self.kind)

    @property
    def growth(self):
        '''
        How the resource grows, or None if it does not.
        '''
        return GROWTH.get(self.kind)

    @property
    def max_stage(self):
        '''
        Its last stage, when it is ready to harvest.
        '''
        return self.growth.stages - 1 if self.growth else 0

    @property
    def mature(self):
        '''
        Whether it is ready to harvest.
        '''
        return self.stage >= self.max_stage

    def update(self, dt):
        '''
        Grows by dt seconds.
        '''
        if self.growth is None or self.mature:
            return

        self.growth_time += dt * self.growth_rate

        while self.growth_time >= self.growth.seconds_per_stage and not self.mature:
            self.growth_time -= self.growth.seconds_per_stage
            self.stage += 1

        if self.mature:
            self.growth_time = 0.0
