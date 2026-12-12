---
name: scan-plan-redraw
description: Reconstruct an editable AutoCAD DWG or DXF floor plan from a poor-quality scan, photograph, PDF, or legacy CAD sheet. Use this skill to redraw the architectural base plan, including walls, openings, and doors, and to align electrical circuits or other building services with that plan.
---

# From a scan to an editable floor plan

Deliver the model in millimeters, an overlay for review, and a short list of locations where the source allows more than one interpretation. For a whole floor, keep a room list and check that the drawing covers every room. The skill includes two examples of the JSON format.

## Prepare the base plan

1. Identify the page, floor, view boundaries, and revision. Compare the architectural DWG, its plotted sheet, and the scan when available. Give priority to verified architectural coordinates and dimension chains. Reuse a detail from a similar floor only where the grid lines, entrances, shafts, and openings match.
2. For a PDF, inspect the entire page, including any vector text and linework over the raster image. Run `python scan_to_cad.py prepare input.pdf work --page 3 --dpi 300` to render the page and create a higher-contrast copy with identical geometry. Page numbers start at 1. Record all points against one fixed image. Check faint lines on the original.
3. Find two widely separated points with known coordinates or a legible dimension with both endpoints visible. Set a local origin and axis direction. Check another known distance, preferably perpendicular to the first, then verify the opposite corner. Record the millimeters per pixel, expected distance, and tolerance, allowing for the width of the scanned lines. If the scale is unknown, record the geometry in pixels until a reference becomes available.
4. If the error grows toward the edge, check the orientation, units, perspective, and paper distortion. For an oblique photograph of a flat sheet, correct the perspective using four verified control points with known relative positions and no three on the same line. Save the transformation and recheck independent dimensions. For local distortions, use separate control points for each zone and check that adjacent zones meet. The built-in registration supports rotation, translation, and uniform scaling.

## Redraw the architecture

- Start with the grid and overall extents. Then draw both faces of the exterior walls, load-bearing walls, partitions, shafts, and stairs. Determine typical wall thicknesses from several clear cross sections. Preserve variations in thickness, offsets, angled walls, and arcs wherever the sheet supports them.
- Trace each wall face on both sides of a noisy junction. Identify an extension line by its relationship to a dimension label, a cable route by tracing it to a device, and a grid line by following it beyond the building outline to the dimension chain. Check neighboring rooms and another copy of the sheet. If a stain obscures a junction and two interpretations remain plausible, flag that location for clarification.
- Trim the wall faces at openings, join corners at shared vertices, and draw the jambs, door leaf, and swing arc using the visible hinge position. Check each window opening on both faces of the wall. Verify the count, order, and widths of openings along every wall. Keep wall lines out of openings. Add a matching entrance on the opposite side only if there is evidence for it on this floor.
- As the agent performing the task, interpret the scan and prepare the geometry yourself. Pick coordinates from views with sufficient resolution, save your own JSON file following the examples, and build the model. For large plans, record the boundaries and shared control points of each crop and align them in one coordinate system. See the [JSON format and commands](MODEL.md).

## Add building services

Keep the verified architecture on separate layers. Match symbols and connection points to the legend. Insert devices as blocks with a meaningful connection point. Use the client’s block library if available. Draw branch circuit routes as polylines. Check circuit assignments against the circuit designation and power source. Treat a crossing as a connection only where the drawing marks it as one.

For each confirmed circuit, trace the path from the source through its branches to the load and any continuation on the next sheet. Verify both endpoints in model coordinates. A polyline can pass behind a symbol or cross another line without connecting to it. After revising a section, recheck the adjacent junctions. Keep each leader annotation close to its landing and check that it is legible on the plot.

## Check and deliver the drawing

1. Overlay the model on the original scan. Inspect both wall faces, every opening, the stairs, changes of direction, service endpoints, and the joins between zones. Also review the geometry against a plain background. Turn off the building services layers and check that the architectural base plan is legible.
2. Reopen the final DWG. The build script reads it back through AutoCAD and compares the units and geometry of the entities it created, including the definitions of the blocks used. Use `inspect_plan.py` to check actual connections, layers, dimensions, and plot settings. Set separate tolerances for CAD connections and for interpreting the raster image.
3. For a finished sheet, use the agreed template. Check the border, paper size, orientation, viewport scale and lock, lineweights, and frozen layers. Compare the displayed dimension text with the measured geometry and inspect a plot at the intended scale.
4. Deliver the DWG, report which overall dimensions you checked and by how much they differed, describe the area covered, and identify unconfirmed details by location. If only a DXF is available, state the actual format. For a public example, crop a small detail, save it as a new raster image, create a fresh CAD drawing in local coordinates, and review both versions. Check labels, the title block, grid numbers, room schedules, the overall building outline, external references, and file properties.

## Details that are easy to miss

- At a doorway, follow each wall face to the jamb. At each side of the opening, the ends of the two faces should meet the transverse line that closes the wall end. Where the wall steps, reconstruct the full sequence of turns. At a post adjoining an exterior wall, check the second wall face and the short transverse segments along the entire facade.
- Put the visible grid lines on a separate layer with a dash-dot linetype. Include their extensions and grid labels. At each stair, check both flights, the edges of every tread, the break line, and the direction of travel. A short set of steps at a change in level may have its own arrow. Check it separately with the electrical layers turned off.
- Enlarge the source around groups of shafts. Check the number and width of compartments, their surrounds, the symbol inside each one, and adjacent embedded components. Use a block for repeated symbols. Check which lines are solid and which are hidden in the specific view.
- Before adding services, list the loads by circuit. Check normal lighting, other circuits, and equipment power separately against the plan and the corresponding schematic. For a composite PDF, check vector additions over the scan. Record the connection point of each device, the terminals on each panel, and the continuation reference shown in the source wherever a route leaves the sheet. With the relevant circuit layer visible, check the connections at balconies, doors, and stair landings.
- Check every type of block reference in the saved DWG with `python check_ports.py plan.dwg ports.json`. The example below defines one rule for a block whose connection point is at its local origin. Set the expected device count from the source. For multiple terminals, define a separate rule for each terminal and circuit layer. The command checks whether a terminal coincides with a line or arc endpoint or an explicit polyline vertex, using model units. Also trace the circuit from its source and verify its designation.

```json
{"tolerance":0.1,"rules":[{"block":"LIGHT","layer":"E-LIGHT","wires":["E-WIRE"],"port":[0,0],"count":2}]}
```

- On the target floor, count light fixtures separately for stair flights, landings, balconies, and the remaining rooms. For each type, match the symbol shape, the letter inside it, and the callout designation to the legend. Keep distinct versions as separate blocks or block variants. Verify the count for each type and the connection of every fixture.
- Where routes share a stretch of wall, trace the run to the push-button station and the branch to the light fixture separately. Enlarge the detail to check bends, line patterns, and connection points. If text obscures a section, state in the handover which two visible points bound the inferred cable path.
- Anchor the tip of each circuit label’s leader to the corresponding section of the route. On a plot at the delivery scale, check that the riser arrow, switch symbol, and letters inside the fixture symbols are distinguishable. When enlarging a symbol, preserve its connection point and orientation.

## Labels, risers, and shafts on power and lighting plans

- Use the ISOCPEUR text style with the `isocpeur.ttf` font file for labels. Apply it to text, block attributes, and multileader content. Reopen the DWG to verify the font actually used, and check that Cyrillic characters are legible on the plot. After a font change, recheck the width of every leader landing. If annotations overlap, move the text and leader elbow into free space while keeping the tip anchored to its object.
- Locate each riser at the center of the solid dot. Consult the legend to choose the symbol that runs to, from, or through the dot. For closely spaced risers, check each direction, cable endpoint, and point of contact with the wall separately. Identify the visible terminals on the panel outline. Trace each outgoing cable through every bend to the equipment or riser. Then verify that the cable endpoints meet the terminals in the saved DWG.
- Match room numbers to the schedule for this floor and illuminance values to the annotations on the plan. If source versions disagree, identify which light fixture symbols were added over the scan on the signed sheet. In a composite shaft block, trace the grille boundary separately from the adjoining compartment with its own internal symbol.

## Recheck the plan after revisions

- Read the room numbers in order from the circles on the plan and compare them with the room schedule for that floor. If sources disagree, retain the legible tag and flag the discrepancy. A schedule entry alone cannot establish where the circle belongs. If the user corrects the numbering, check the saved attribute values and make sure no extra tag remains at the specified location.
- For a leader listing circuits, follow the line from its landing through every bend to the riser dot. Preserve that path. Reopen the DWG, verify that the multileader tip coincides with the center of the dot, and inspect the detail at plot scale.
- Read the chain of grid dimensions from the source and verify each span and the total. Create DIMENSION entities with their extension line origins on the grid lines. If a measurement differs from the labeled span, check the registration and grid positions. In the saved DWG, verify each measured dimension without overriding the numeric value with text.
- If the floor is being compared with the scan, regenerate the comparison from the latest saved DWG after revisions. Show the entire floor alongside the original at the same scale and with matching extents. Label the revision and deliver the combined image with the drawing.
