from collections import deque


NEIGHBORS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def walkable_neighbors(world, x, y):
    '''
    The walkable tiles next to one.
    '''
    for dx, dy in NEIGHBORS:
        nx, ny = x + dx, y + dy

        if world.in_bounds(nx, ny) and world.terrain_at(nx, ny).walkable and (nx, ny) not in world.territories.blocked:
            yield nx, ny


def find_path(world, start, is_goal, max_distance=None):
    '''
    Breadth-first search over walkable tiles, from start to the nearest
    tile for which is_goal(x, y) is true.

    Returns the tiles to walk through, start excluded and goal included
    (empty if start is already a goal), or None if no goal is reachable
    within max_distance steps.
    '''
    if is_goal(*start):
        return []

    came_from = {start: None}
    queue = deque([(start, 0)])

    while queue:
        tile, distance = queue.popleft()

        if max_distance is not None and distance >= max_distance:
            continue

        for neighbor in walkable_neighbors(world, *tile):
            if neighbor in came_from:
                continue

            came_from[neighbor] = tile

            if is_goal(*neighbor):
                return _rebuild(came_from, neighbor)

            queue.append((neighbor, distance + 1))

    return None


def _rebuild(came_from, tile):
    path = []

    while came_from[tile] is not None:
        path.append(tile)
        tile = came_from[tile]

    path.reverse()

    return path
