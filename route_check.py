"""Check a sequence of route entities in the coordinate system of the selected space."""
from math import isfinite

from ezdxf.math import Vec3


def route_ends(space, token):
    handle, *section = token.upper().split(':')
    entity = space.doc.entitydb.get(handle)
    if entity is None or entity.dxf.owner != space.layout_key:
        raise ValueError(f'{handle}: entity not found in {space.name}')
    kind = entity.dxftype()
    if kind == 'LINE':
        points = [entity.dxf.start, entity.dxf.end]
    elif kind == 'ARC':
        points = [entity.start_point, entity.end_point]
    elif kind == 'LWPOLYLINE' and not entity.closed:
        points = list(entity.vertices_in_wcs())
    else:
        raise ValueError(f'{handle}: expected LINE, ARC, or an open LWPOLYLINE')
    if len(points) < 2:
        raise ValueError(f'{handle}: too few vertices')
    if not section:
        return points[0], points[-1]
    if len(section) != 2 or not all(s.isdecimal() for s in section):
        raise ValueError(f'{token}: specify a handle or handle:i:j with zero-based vertex indices')
    first, last = map(int, section)
    if first == last or max(first, last) >= len(points):
        raise ValueError(f'{token}: choose two distinct vertex indices from 0 to {len(points)-1}')
    return points[first], points[last]


def check_route(space, tokens, start, end, tolerance):
    if not isfinite(tolerance) or tolerance < 0 or not all(isfinite(v) for v in (*start, *end)):
        raise ValueError('Coordinates must be finite. Tolerance must be finite and nonnegative.')
    reachable = [Vec3(start)]
    previous = 'start'
    for token in tokens:
        a, b = route_ends(space, token)
        next_points = []
        gaps = []
        for entry, exit_point in ((a, b), (b, a)):
            gap = min(p.distance(entry) for p in reachable)
            gaps.append(gap)
            if gap <= tolerance:
                next_points.append(exit_point)
        if not next_points:
            raise ValueError(f'{previous} → {token}: nearest valid endpoints are {min(gaps):.6g} drawing units apart')
        reachable, previous = next_points, token
    gap = min(p.distance(Vec3(end)) for p in reachable)
    if gap > tolerance:
        raise ValueError(f'{previous} → end: gap of {gap:.6g} drawing units')
    print(f'Route segments: {len(tokens)}. All joins and both endpoints are within {tolerance:g} drawing units.')
