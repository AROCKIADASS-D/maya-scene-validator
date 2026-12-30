"""Read-only polygon checks. Maya is imported only when scanning a scene."""
from collections import Counter
import json
import re


def check_mesh(path, faces, uv_counts):
    """Use polygon vertex IDs and per-face assigned UV counts in face order."""
    if len(faces) != len(uv_counts):
        raise ValueError("Expected one UV count per face")
    issues = []

    def report(code, component):
        issues.append({"mesh": path, "code": code, "component": component})

    name = path.split("|")[-1].split(":")[-1]
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*_GEO", name):
        report("NAME_POLICY", name)
    if not faces:
        report("EMPTY_MESH", "mesh")

    edges = Counter()
    for index, (vertices, assigned) in enumerate(zip(faces, uv_counts)):
        component = f"f[{index}]"
        size = len(vertices)
        if size < 3 or len(set(vertices)) != size:
            report("INVALID_FACE", component)
            # Do not let repeated vertices inflate edge incidence.
            continue
        if size > 4:
            report("NGON", component)
        if assigned != size:
            report("INCOMPLETE_UVS", component)
        for i, vertex in enumerate(vertices):
            edges[tuple(sorted((vertices[i - 1], vertex)))] += 1
    for (a, b), count in sorted(edges.items()):
        if count > 2:
            report("EDGE_OVERUSED", f"vertices {a}, {b}")
    return issues


def scan_scene():
    """Inspect non-intermediate mesh paths and the current UV set without edits."""
    import maya.api.OpenMaya as om
    import maya.cmds as cmds

    paths = sorted(cmds.ls(dag=True, type="mesh", long=True, allPaths=True,
                           noIntermediate=True) or [])
    issues = []
    for path in paths:
        selection = om.MSelectionList()
        selection.add(path)
        mesh = om.MFnMesh(selection.getDagPath(0))
        faces = [list(mesh.getPolygonVertices(i)) for i in range(mesh.numPolygons)]
        counts = list(mesh.getAssignedUVs()[0]) if mesh.numUVs else [0] * len(faces)
        issues.extend(check_mesh(path.rsplit("|", 1)[0], faces, counts))
    return {"mesh_paths": len(paths), "issues": issues}


if __name__ == "__main__":
    print(json.dumps(scan_scene(), indent=2))
