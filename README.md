# Scan Plan Redraw

This Codex skill helps you redraw a poor-quality floor plan scan as an editable AutoCAD DWG. The agent reconstructs walls, openings, and doors from the scan and any legible dimensions. You can then add electrical circuits or other building services to that architectural base plan. The agent saves the geometry and calibration in a separate JSON file, so you can revise a single detail, rebuild the drawing, and check its connections.

### What the result looks like

| Detail from the scan | Reconstructed wall faces over the scan |
| --- | --- |
| ![Bend in a wall on the original scan](wall-detail.png) | ![Both wall faces after redrawing](wall-detail-overlay.png) |

This crop from a real drawing shows just one bend in a wall. Two editable polylines represent the wall faces. The scale comes from the original sheet. The crop itself contains no dimension label. [Download the DWG](wall-detail.dwg) · [View the geometry and calibration](wall-detail.json)

| Practice scan with noise and a stripe | Architectural and electrical layers over the scan |
| --- | --- |
| ![Fictional floor plan with simulated scan artifacts](demo.png) | ![Walls, doors, light fixtures, and a cable route](demo-overlay.png) |

The fictional example contains 15 model space entities, including two door swing arcs, two light fixture block references, and one cable route. All model coordinates are in millimeters. Use this example to check that you can reproduce the drawing and to see how to structure your own JSON file. [Download the DWG](demo.dwg) · [View the geometry and calibration](demo.json)

### Installation and first run

Clone the repository into your personal skills directory and install the dependencies in your Python environment. The skill was tested on Windows with Python 3.12 and AutoCAD 2023. Python and the listed packages are sufficient to build a DXF. Writing and reopening a DWG requires AutoCAD Core Console.

```powershell
git clone https://github.com/frieddum/scan-plan-redraw.git "$env:USERPROFILE/.agents/skills/scan-plan-redraw"
Set-Location "$env:USERPROFILE/.agents/skills/scan-plan-redraw"
python -m pip install -r requirements.txt
python scan_to_cad.py build demo.png demo.json check.dwg
```

Try this prompt in Codex.

> Use scan-plan-redraw to redraw the second sheet as a DWG. First reconstruct the architectural base plan and check it against the dimension chains. Then add the lighting layout. Show me the overlay and flag any openings you can’t read with confidence.

The agent reads the sheet, reconciles the dimensions, and records the geometry in JSON. The script builds the drawing from that file, checks the reference dimensions, and compares the geometry after saving and reopening the DWG. Each new floor plan requires its own interpretation. [Skill instructions](SKILL.md) · [JSON format and commands](MODEL.md)

### Test results

Sections of exterior walls, partitions, and doors were traced manually on two scans from real projects. AutoCAD checks covered 10 entities on the first scan and 8 on the second. A horizontal span labeled 4,200 mm measured 4,179.9 mm and 4,169.6 mm respectively. Each absolute difference was equivalent to about one pixel in the corresponding overview image. The tests did not assess accuracy perpendicular to that span or coverage of the entire floor.

### Related projects

- Reconstructing dimensioned geometry from a reference and checking the result. [AutoCAD Reference Rebuild](https://github.com/designrye846-ux/autocad-reference-rebuild)
- Workflows for electrical drawings. [CAD Electrical Drawing](https://github.com/fu1997rui-hash/cad-electrical-drawing)
- Native AutoCAD dimensions and checking plotted output. [AutoCAD Drawing Skill](https://github.com/XTL8866/autocad-drawing-skill)
- Leader placement and sheet layout. [CAD Callout Pair Layout](https://github.com/capskov/cad-callout-pair-layout) · [Luna CAD Sheet Layout](https://github.com/capskov/luna-cad-sheet-layout)
- Computer vision for detecting walls and openings. [Floorplan to 3D](https://github.com/Yytsi/floorplan-to-3d)
