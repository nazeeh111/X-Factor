"""Exhaustive small-domain check of optimal adaptive coordinate query depth."""
from functools import lru_cache


def minimum_depth(points, worlds, answers):
    """Worlds are truth-table masks and answers are the requested output per mask."""
    @lru_cache(None)
    def depth(possible):
        if len({answers[world] for world in possible}) == 1:
            return 0

        splits = []
        for index in range(points):
            bit = 1 << index
            yes = tuple(world for world in possible if world & bit)
            no = tuple(world for world in possible if not world & bit)
            if yes and no:
                splits.append(1 + max(depth(yes), depth(no)))
        return min(splits)

    return depth(tuple(worlds))


if __name__ == "__main__":
    for n in range(5):
        points = 2 ** n
        singleton_worlds = [1 << index for index in range(points)]
        worlds = [0, *singleton_worlds]
        emptiness = minimum_depth(points, worlds, {world: bool(world) for world in worlds})
        location = minimum_depth(points, singleton_worlds, {
            world: index for index, world in enumerate(singleton_worlds)
        })
        if (emptiness, location) != (points, points - 1):
            raise SystemExit(f"unexpected optimum for n={n}: {(emptiness, location)}")
        print(f"n={n} emptiness={emptiness} exact-one location={location}")
