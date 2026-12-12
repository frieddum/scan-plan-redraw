# Geometry, calibration, and build commands

Measure pixel coordinates from the top left of the original image. In model space, the Y axis points up. See [demo.json](demo.json) for a complete example and [wall-detail.json](wall-detail.json) for the two faces of a single wall.

| Field | What to provide |
| --- | --- |
| `image_size` | Image width and height in pixels. If you crop the image, recalculate the pixel coordinates of the control points and geometry. |
| `calibration.px`, `calibration.mm` | Two points on the image and the corresponding two points in model space, in the same order. For a local origin, you can set the first model point to [0, 0]. |
| `checks` | An array of independent reference dimensions. For each, provide a `label`, two image points in `px`, the expected distance in `mm`, and the allowed deviation in `tolerance_mm`. If a deviation exceeds the tolerance, the build stops before writing the output. An empty array indicates that the scale has no independent check on this image. |
| `layers` | A dictionary keyed by layer name. Supply the AutoCAD color index in `aci`, the lineweight in hundredths of a millimeter in `weight`, and the overlay color in `overlay` using #RRGGBB. |
| `entities` | Model space entities. Each has a `type`, a `layer`, and points in either `px` or `mm`. Use millimeters for positions established by dimensions on the sheet and pixels for positions observed on the scan. |
| `blocks` | An optional dictionary keyed by block name. Each entry lists primitives in local millimeter coordinates. The block origin is the insertion base point. An `insert` takes one point, a block `name`, and an optional `rotation` in degrees counterclockwise in model space. |

Supply two points for a `line`. For a `polyline`, list the vertices and set `closed: true` if needed. An `arc` requires a start point, an intermediate point **on the arc**, and an end point, in that order. A `circle` requires its center and a point on its circumference. In the example, each door consists of a door leaf and a swing arc. Both wall faces have a gap that matches the width of the opening.

Run the commands from the skill directory, substituting your own paths. Quote paths that contain spaces.

```console
python scan_to_cad.py prepare input.pdf work --page 1 --dpi 300
python scan_to_cad.py build work/scan.png work/model.json work/plan.dwg
python inspect_plan.py work/plan.dwg --layout Model --plot --dims
```

The person or agent interpreting the scan creates `work/model.json`. The `build` command saves a raster overlay beside the drawing and keeps the scan out of the CAD model. To produce a DXF, use an output filename ending in `.dxf`. To produce a DWG, install AutoCAD for Windows with Core Console. The script builds the drawing in a temporary directory and replaces an existing DWG only after successfully reopening and checking the new file.

Find the handles of the entities along the selected route in CAD properties or by reading the DXF. Supply the handles in traversal order. To follow a branch from an interior vertex, use `HANDLE:i:j` with zero-based vertex indices. The following command checks a route between the insertion points of two light fixtures in the supplied DWG. For another drawing, substitute its handles and coordinates.

```console
python inspect_plan.py demo.dwg --layout Model --route 45 --start 1000 -1300 --end 6200 -1300 --tol 0.01
```
