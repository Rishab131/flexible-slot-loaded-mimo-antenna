#!/usr/bin/env python3
"""Regenerate the four-port layout from AEDT 2025 R2 archived planar facets.

Requires KiCad 10's pcbnew Python module. Run from any directory.
"""
from collections import Counter
from pathlib import Path
from struct import iter_unpack, unpack_from

import pcbnew as pcb

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[1] / "models/hfss/Project13.aedtresults/mf_1/GeometryCache/BodyCache"
OUT = HERE / "four-port-flex.kicad_pcb"
UNIT = 1_000_000  # KiCad internal units per mm.
SIDE = 56
OFFSET = 20
BODIES = {
    890: (pcb.F_Cu, 0.8, 2, 361.60425),
    1002: (pcb.F_Cu, 0.8, 2, 361.60425),
    1454: (pcb.F_Cu, 0.8, 2, 361.60425),
    1577: (pcb.F_Cu, 0.8, 2, 361.60425),
    1526: (pcb.B_Cu, 0.0, 6, 666.0),
}


def xy(x, y):
    """Screen coordinates, viewed from the front, shared by both copper layers."""
    return round((OFFSET + x) * UNIT), round((OFFSET + SIDE - y) * UNIT)


def twice_area(loop):
    return sum(x1 * y2 - y1 * x2 for (x1, y1), (x2, y2) in zip(loop, loop[1:] + loop[:1]))


def polygon_from_facets(body, z_expected, loops_expected, expected_area):
    data = (CACHE / f"{body:07d}.fct").read_bytes()
    magic, version, body_id, count = unpack_from("<4I", data)
    assert (magic, version, body_id) == (0x41424344, 4, body)
    xyz = [unpack_from("<iddd", data, 16 + 64 * i)[1:] for i in range(count)]
    assert all(abs(z - z_expected) <= 1e-9 for _, _, z in xyz)
    assert all(-1e-8 <= v <= SIDE + 1e-8 for x, y, _ in xyz for v in (x, y))
    coords = [xy(x, y) for x, y, _ in xyz]
    pos = 16 + 64 * count
    faces, _, ntri = unpack_from("<3I", data, pos)
    assert faces == 1
    triangles = [[coords[i] for i in t] for t in iter_unpack("<3I", data[pos + 12 : pos + 12 + 12 * ntri])]
    assert len(triangles) == ntri and all(twice_area(tri) > 0 for tri in triangles)
    area = sum(twice_area(tri) for tri in triangles)
    counts = Counter(tuple(sorted((a, b))) for tri in triangles for a, b in zip(tri, tri[1:] + tri[:1]))
    assert set(counts.values()) == {1, 2}
    boundary = {}
    for tri in triangles:
        for a, b in zip(tri, tri[1:] + tri[:1]):
            if counts[tuple(sorted((a, b)))] == 1:
                assert a not in boundary
                boundary[a] = b
    loops = []
    while boundary:
        start = min(boundary)
        loop = [start]
        while (nxt := boundary.pop(loop[-1])) != start:
            loop.append(nxt)
        loops.append(loop)
    assert len(loops) == loops_expected
    loops.sort(key=twice_area, reverse=True)
    assert twice_area(loops[0]) > 0 and all(twice_area(loop) < 0 for loop in loops[1:])
    assert sum(twice_area(loop) for loop in loops) == area
    assert abs(area / 2 / UNIT**2 - expected_area) < 1e-4
    poly = pcb.SHAPE_POLY_SET()
    poly.NewOutline()
    for x, y in loops[0]:
        poly.Append(x, y)
    for loop in loops[1:]:
        h = poly.NewHole(0)
        for x, y in loop:
            poly.Append(x, y, 0, h)
    return poly, area / 2 / UNIT**2, triangles


def generate():
    board = pcb.BOARD()
    board.SetCopperLayerCount(2)
    settings = board.GetDesignSettings()
    settings.SetBoardThickness(round(0.8 * UNIT))

    outline = pcb.PCB_SHAPE(board)
    outline.SetShape(pcb.SHAPE_T_RECT)
    outline.SetStart(pcb.VECTOR2I(*xy(0, SIDE)))
    outline.SetEnd(pcb.VECTOR2I(*xy(SIDE, 0)))
    outline.SetWidth(round(0.05 * UNIT))
    outline.SetLayer(pcb.Edge_Cuts)
    board.Add(outline)

    expected = {pcb.F_Cu: [], pcb.B_Cu: []}
    for body, (layer, z, loops, area) in BODIES.items():
        polygon, exact_area, _ = polygon_from_facets(body, z, loops, area)
        geom = pcb.PCB_SHAPE(board)
        geom.SetShape(pcb.SHAPE_T_POLY)
        geom.SetLayer(layer)
        geom.SetWidth(0)
        geom.SetFilled(True)
        geom.SetPolyShape(polygon)  # KiCad fractures interior cutouts for Gerber plotting.
        assert abs(geom.GetPolyShape().Area() / UNIT**2 - exact_area) < 1e-4
        board.Add(geom)
        expected[layer].append(exact_area)
        print(f"Body {body}: {loops} loops, conductive area {exact_area:.8f} mm^2")

    assert pcb.SaveBoard(str(OUT), board) is not False
    loaded = pcb.LoadBoard(str(OUT))
    assert loaded.GetCopperLayerCount() == 2
    assert loaded.GetDesignSettings().GetBoardThickness() == round(0.8 * UNIT)
    assert len(list(loaded.GetFootprints())) == len(list(loaded.GetTracks())) == 0
    shapes = list(loaded.GetDrawings())
    edge = [s for s in shapes if s.GetLayer() == pcb.Edge_Cuts]
    assert len(edge) == 1 and edge[0].GetStart() == pcb.VECTOR2I(*xy(0, SIDE))
    assert edge[0].GetEnd() == pcb.VECTOR2I(*xy(SIDE, 0))
    for layer, vals in expected.items():
        plotted = sorted(s.GetPolyShape().Area() / UNIT**2 for s in shapes if s.GetLayer() == layer)
        assert len(plotted) == len(vals)
        assert all(abs(a - b) < 1e-4 for a, b in zip(plotted, sorted(vals)))
    print("KiCad board round-trip validated: 56 x 56 mm, 0.8 mm, four F.Cu polygons, one B.Cu polygon.")


if __name__ == "__main__":
    generate()
