# Maya scene validator

A small read-only preflight for polygon assets. Run it before export to locate topology and UV problems without changing an artist’s selection or modifying the scene.

[Validation rules and Maya adapter](scene_validator.py) · [Seven regression tests](test_scene.py) · [My technical art portfolio](https://www.arockiadass.in/)

## Try the rules outside Maya

With Python 3.9+ from the repository root, run `python -m unittest -v`. The core uses the standard library. All seven tests passed in standalone Python. The Maya adapter still needs an in-editor smoke test.

```python
from scene_validator import check_mesh

# A five-sided face without UVs
print(check_mesh("|Plant|Valve_GEO", [[0, 1, 2, 3, 4]], [0]))
```

This reports `NGON` and `INCOMPLETE_UVS` on `f[0]`. Each finding includes the transform path, rule code and component.

## Run in Maya

Put `scene_validator.py` on Maya’s Python path. In a Python 3 Maya Script Editor tab, run:

```python
import json
from scene_validator import scan_scene
print(json.dumps(scan_scene(), indent=2))
```

For a smoke test, create a default polygon cube named pCube1. Expect a naming finding. Rename its transform to Cube_GEO, then repeat. The naming finding should disappear.

## Scope and trade-offs

- Transform names follow an example `_GEO` suffix policy. Namespace prefixes are ignored.
- A single pass counts undirected polygon edges. Three or more incident faces trigger a finding. Open boundaries are allowed.
- Empty meshes and malformed faces are reported. Invalid faces are skipped when counting edges.
- UV checks compare assigned counts with face sizes in the current set. They do not detect overlapping shells or out-of-range coordinates.
- The adapter inspects non-intermediate mesh paths, including instances. Memory grows with mesh size. This is a focused sample, not an exhaustive export gate.

Independent demonstration prepared with AI assistance. No client assets or proprietary product source are included.
