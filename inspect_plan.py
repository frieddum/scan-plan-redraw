"""List the contents of an AutoCAD layout or block definition."""
import argparse
from collections import Counter, defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory

import ezdxf
from ezdxf.lldxf.const import VSF_VIEWPORT_ZOOM_LOCKING


def print_plot_info(space, layers, explicit_colors):
    print('Drawing layer properties:')
    for name in sorted(layers):
        if name not in space.doc.layers:
            print(f'  {name}: missing layer definition')
            continue
        layer = space.doc.layers.get(name)
        props = [f'ACI {layer.color}', layer.dxf.linetype, f'DXF lineweight {layer.dxf.lineweight}']
        if layer.rgb is not None:
            props.append(f'RGB {tuple(layer.rgb)}')
        if layer.is_off():
            props.append('off')
        if layer.is_frozen():
            props.append('frozen')
        if not layer.dxf.plot:
            props.append('plotting disabled')
        if explicit_colors[name]:
            props.append(f'entities with explicit colors: {explicit_colors[name]}')
        print(f'  {name}: ' + ', '.join(props))
    if not space.is_any_paperspace or space.is_block_layout:
        return
    d = space.dxf
    styles = 'enabled' if d.plot_layout_flags & space.PLOT_PLOTSTYLES else 'disabled'
    print(f'Layout: {d.plot_configuration_file or "no plotter specified"}, '
          f'{d.paper_size or "no paper size specified"}, plot style table: '
          f'{d.current_style_sheet or "none"}, plot styles {styles}.')
    for vp in space.query('VIEWPORT'):
        if vp.dxf.id == 1:  # system viewport in paper space
            continue
        frozen = ', '.join(sorted(vp.frozen_layers)) or 'none'
        print(f'  Viewport {vp.dxf.handle}: frozen layers = {frozen}')
        lock = 'yes' if vp.dxf.flags & VSF_VIEWPORT_ZOOM_LOCKING else 'no'
        print(f'    paper/model = {vp.get_scale():.8g}, view twist = {vp.dxf.view_twist_angle:g}°, '
              f'scale locked: {lock}')


def inspect(space, plot=False):
    layers = defaultdict(Counter)
    inserts = Counter()
    explicit_colors = Counter()
    for entity in space:
        kind = entity.dxftype()
        counts = layers[entity.dxf.layer]
        counts[kind] += 1
        if plot and (entity.dxf.hasattr('true_color') or entity.dxf.get('color', 256) not in (0, 256)):
            explicit_colors[entity.dxf.layer] += 1
        if kind == 'HATCH':
            counts['HATCH boundary paths'] += len(entity.paths)
        elif kind == 'INSERT':
            inserts[entity.dxf.name] += 1
    print(f'{space.name}: {len(space)} entities directly in this layout or block definition.')
    for layer, counts in sorted(layers.items()):
        print(f'  {layer}: ' + ', '.join(f'{k}={n}' for k, n in counts.most_common()))
    if inserts:
        print('Block references. Use --block followed by a name to inspect its contents.')
        for name, count in inserts.most_common():
            print(f'  {count} × {name}')
    if any(e.dxftype() == 'VIEWPORT' and e.dxf.id > 1 for e in space):
        print('Check the plan shown in the viewport in the corresponding area of model space.')
    if plot:
        print_plot_info(space, layers, explicit_colors)


def print_linear_dimensions(space):
    dimensions = [d for d in space.query('DIMENSION') if d.dimtype in (0, 1)]
    print(f'{space.name}: linear and aligned dimensions = {len(dimensions)}.')
    for dimension in dimensions:
        d = dimension.dxf
        override = d.get('text', '')
        if not override or override == '<>':
            label = 'automatic text'
        elif not override.strip():
            label = 'text suppressed'
        elif '<>' in override:
            label = f'template {override!r}'
        else:
            label = f'text override {override!r}'
        geometry = dimension.get_geometry_block()
        strings = []
        if geometry is not None:
            for entity in geometry.query('TEXT MTEXT'):
                strings.append(entity.plain_text())
        text = ' | '.join(strings) or 'no text in the dimension graphics'
        try:
            factor = dimension.override().get('dimlfac', 1.0)
        except ezdxf.DXFTableEntryError:
            factor = 'missing style'
        print(f'  {d.handle} [{d.layer}]: measured {dimension.get_measurement():.12g} drawing units, '
              f'style {d.dimstyle}, DIMLFAC={factor}, {label}, displayed text: {text}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('drawing', type=Path)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--layout', help='layout name or Model')
    group.add_argument('--block', help='name of the block definition containing the plan')
    parser.add_argument('--plot', action='store_true', help='show layer properties and layout plot settings')
    parser.add_argument('--dims', action='store_true', help='compare measured values with stored text for linear and aligned dimensions')
    parser.add_argument('--route', nargs='+', metavar='HANDLE', help='check route entities in traversal order')
    parser.add_argument('--start', nargs=2, type=float, metavar=('X', 'Y'), help='route start point')
    parser.add_argument('--end', nargs=2, type=float, metavar=('X', 'Y'), help='route end point')
    parser.add_argument('--tol', type=float, help='connection tolerance in drawing units')
    args = parser.parse_args()
    if args.route and (args.start is None or args.end is None or args.tol is None):
        parser.error('--route requires --start X Y, --end X Y, and --tol')
    if not args.route and any(arg is not None for arg in (args.start, args.end, args.tol)):
        parser.error('--start, --end, and --tol require --route')
    with TemporaryDirectory(prefix='eom_inspect_') as temp:
        path = args.drawing
        if path.suffix.lower() == '.dwg':
            import acad
            path = Path(temp) / 'copy.dxf'
            acad.dwg2dxf(args.drawing, path)
        doc = ezdxf.readfile(path)
        if args.block is not None:
            space = doc.blocks.get(args.block)
            if space is None:
                parser.error(f'Block {args.block} not found')
        else:
            try:
                space = doc.layouts.get(args.layout)
            except KeyError:
                parser.error('Available layouts: ' + ', '.join(doc.layout_names()))
        if args.plot or not (args.route or args.dims):
            inspect(space, plot=args.plot)
        if args.dims:
            print_linear_dimensions(space)
        if args.route:
            from route_check import check_route
            try:
                check_route(space, args.route, args.start, args.end, args.tol)
            except ValueError as error:
                parser.exit(1, f'Route verification failed: {error}\n')


if __name__ == '__main__':
    main()
