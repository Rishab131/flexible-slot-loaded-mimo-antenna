#!/usr/bin/env python3
"""Translate final planar operations of AEDT's 'Single element' into a KiCad 10 board.
Run with a Python interpreter that can import KiCad's pcbnew module.
"""
from functools import lru_cache
from pathlib import Path
import argparse
import math
import re

import pcbnew as pcb

NM_PER_MM = 1_000_000
CIRCLE_SEGMENTS = 720  # radius 5 mm: max sagitta < 0.000048 mm
EXPECTED_LAYER_Z = {994: 0.8, 404: 0.0}


def nm(mm):
    return round(mm * NM_PER_MM)


def polygon(points):
    result = pcb.SHAPE_POLY_SET()
    result.NewOutline()
    for x, y in points:
        result.Append(nm(x), nm(y))
    return result


def rectangle(x, y, width, height):
    return polygon([(x, y), (x + width, y), (x + width, y + height), (x, y + height)])


def value(op, key, unit="mm"):
    match = re.search(rf"(?m)^\s*{re.escape(key)}='([+-]?[0-9.]+){unit}'\s*$", op)
    if not match:
        raise ValueError(f"Missing numeric {key} ({unit})")
    return float(match[1])


def named_block(text, name):
    match = re.search(rf"(?ms)^(\t*)\$begin '{re.escape(name)}'\n(.*?)^\1\$end '{re.escape(name)}'$", text)
    if not match:
        raise ValueError(f"Missing block: {name}")
    return match[2]


def geometry(path):
    project = path.read_bytes().decode("latin-1")
    match = re.search(r"(?ms)^\t\tName='Single element'\n(.*?)^\t\$end 'HFSSModel'", project)
    if not match:
        raise ValueError("Cannot find 'Single element' HFSS model")
    contents = named_block(match[1], "GeometryCore")
    ops = {}
    predecessor = {}
    for part in re.findall(r"(?ms)^\t{6}\$begin 'GeometryPart'\n(.*?)^\t{6}\$end 'GeometryPart'$", contents):
        previous = None
        for op in re.findall(r"(?ms)^\t{8}\$begin 'Operation'\n(.*?)^\t{8}\$end 'Operation'$", part):
            key = int(re.search(r"(?m)^\s*ID=(\d+)$", op)[1])
            ops[key] = op
            predecessor[key] = previous
            previous = key

    @lru_cache(None)
    def build(k):
        op = ops[k]
        typ = re.search(r"OperationType='([^']+)'", op)[1]
        if typ == "Rectangle":
            assert "WhichAxis='Z'" in op
            return rectangle(*(value(op, name) for name in ("XStart", "YStart", "Width", "Height"))), value(op, "ZStart")
        if typ == "Circle":
            assert "WhichAxis='Z'" in op
            x, y, radius = [value(op, name) for name in ("XCenter", "YCenter", "Radius")]
            points = [(x + radius * math.cos(2*math.pi*i/CIRCLE_SEGMENTS),
                       y + radius * math.sin(2*math.pi*i/CIRCLE_SEGMENTS)) for i in range(CIRCLE_SEGMENTS)]
            return polygon(points), value(op, "ZCenter")
        if typ == "CoverLines":
            return build(predecessor[k])
        if typ == "Rotate":
            assert "RotateAxis='Z'" in op
            old, z = build(predecessor[k])
            assert old.OutlineCount() == 1 and not old.HasHoles()
            angle = math.radians(value(op, "RotateAngle", "deg"))
            c, s = math.cos(angle), math.sin(angle)
            pts = [(p.x / NM_PER_MM, p.y / NM_PER_MM) for p in old.COutline(0).CPoints()]
            return polygon([(c*x - s*y, s*x + c*y) for x, y in pts]), z
        if typ in {"Unite", "Substract"}:
            blank = int(re.search(r"BlankOperation=(\d+)", op)[1])
            tools = [int(i) for i in re.search(r"ToolOperations\(([0-9, ]+)\)", op)[1].split(",")]
            source, z = build(blank)
            result = pcb.SHAPE_POLY_SET(source)
            for tool in tools:
                piece, ztool = build(tool)
                assert ztool == z
                (result.BooleanAdd if typ == "Unite" else result.BooleanSubtract)(piece)
            return result, z
        raise ValueError(f"Unexpected planar operation: {k} ({typ})")

    substrate = ops[33]
    x, y, z, w, h, t = [value(substrate, key) for key in
                         ("XPosition", "YPosition", "ZPosition", "XSize", "YSize", "ZSize")]
    assert (x, y, z, w, h, t) == (-10, -15, 0, 20, 30, 0.8)
    layers = {}
    for opid, layerz in EXPECTED_LAYER_Z.items():
        copper, actualz = build(opid)
        assert actualz == layerz
        bounded = pcb.SHAPE_POLY_SET(copper)
        bounded.BooleanSubtract(rectangle(x, y, w, h))
        assert bounded.OutlineCount() == 0, f"Operation {opid} extends beyond substrate"
        layers[opid] = copper
    return layers, (x, y, w, h, t)


def board_coordinates(x_nm, y_nm):
    # Front view, HFSS +y upward vs KiCad canvas +y downward.
    return pcb.VECTOR2I(nm(60) + x_nm, nm(60) - y_nm)


def make_board(src, dest):
    layers, (x, y, w, h, t) = geometry(src)
    board = pcb.BOARD()
    board.SetCopperLayerCount(2)
    board.GetDesignSettings().SetBoardThickness(nm(t))
    outline = pcb.PCB_SHAPE(board)
    outline.SetLayer(pcb.Edge_Cuts)
    outline.SetShape(pcb.SHAPE_T_RECT)
    outline.SetStart(board_coordinates(nm(x), nm(y + h)))
    outline.SetEnd(board_coordinates(nm(x + w), nm(y)))
    outline.SetWidth(nm(0.05))
    board.Add(outline)
    for operation, layer in ((994, pcb.F_Cu), (404, pcb.B_Cu)):
        p = layers[operation]
        print(f"AEDT operation {operation}: {p.OutlineCount()} outline(s), "
              f"{sum(p.HoleCount(j) for j in range(p.OutlineCount()))} aperture contour(s), "
              f"area {p.Area()/NM_PER_MM**2:.6f} mm²")
        p.Fracture()
        for j in range(p.OutlineCount()):
            outline = pcb.SHAPE_POLY_SET()
            outline.NewOutline()
            for vertex in p.COutline(j).CPoints():
                pt = board_coordinates(vertex.x, vertex.y)
                outline.Append(pt.x, pt.y, -1, -1, True)
            item = pcb.PCB_SHAPE(board)
            item.SetShape(pcb.SHAPE_T_POLY)
            item.SetLayer(layer)
            item.SetPolyShape(outline)
            item.SetFilled(True)
            item.SetWidth(0)
            board.Add(item)
    if not pcb.SaveBoard(str(dest), board):
        raise RuntimeError("Failed to save board")
    loaded = pcb.LoadBoard(str(dest))
    assert loaded.GetCopperLayerCount() == 2
    assert loaded.GetDesignSettings().GetBoardThickness() == nm(t)
    for layer, opid in ((pcb.F_Cu, 994), (pcb.B_Cu, 404)):
        shapes = [s for s in loaded.GetDrawings() if s.GetLayer() == layer]
        expected = layers[opid].Area()
        assert shapes and all(s.IsSolidFill() and s.GetWidth() == 0 for s in shapes)
        copper_areas = sum(s.GetPolyShape().Area() for s in shapes)
        assert abs(abs(copper_areas)-abs(expected)) / NM_PER_MM**2 < 0.00001
    print("Saved board reloads; copper areas preserved.")


if __name__ == "__main__":
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--aedt", type=Path, default=here.parent.parent / "models/hfss/Project13.aedt")
    parser.add_argument("--output", type=Path, default=here / "single-element.kicad_pcb")
    args = parser.parse_args()
    make_board(args.aedt, args.output)
