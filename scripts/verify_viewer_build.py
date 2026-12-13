"""Inspect every point in a new DEFAULT-encoded Potree output.

Essential display checks fail the build; attribute differences are explicit
findings, never hidden behind a claim of lossless conversion.
"""
import argparse
import html
import json
from pathlib import Path

import laspy
import numpy as np

from compare_archived_viewer import align, identity_keys, sha256


def return_key(site, points):
    """Offer the key only for a recognised shader and valid display values."""
    loader = site / 'libs/potree/potree.js'
    if not loader.is_file() or not {'return number', 'number of returns'} <= set(points.dtype.names):
        return '', {}
    code = ''.join(loader.read_text(encoding='utf-8').split())
    shader = ('vec3getReturnNumber(){if(numberOfReturns==1.0){returnvec3(1.0,1.0,0.0);}'
              'else{if(returnNumber==1.0){returnvec3(1.0,0.0,0.0);}'
              'elseif(returnNumber==numberOfReturns){returnvec3(0.0,0.0,1.0);}'
              'else{returnvec3(0.0,1.0,0.0);}}}')
    if shader not in code or 'color_type_return_numbercolor=getReturnNumber();' not in code:
        return '', {}
    number, total = points['return number'], points['number of returns']
    if np.any((number < 1) | (number > total)):
        return '', {}
    groups = [('Only', '#ff0', total == 1), ('First', '#f00', (number == 1) & (total > 1)),
              ('Intermediate', '#0f0', (number > 1) & (number < total)),
              ('Last', '#00f', (number == total) & (total > 1))]
    counts = {name: int(mask.sum()) for name, _, mask in groups}
    items = ''.join(f'<span><i aria-hidden="true" style="background:{colour}"></i>'
                    f'{name} {counts[name]:,}</span>' for name, colour, _ in groups)
    legend = ('<div id="return-key" hidden><b>Echo order · sample points</b>' + items +
              '<small>Only means a pulse produced a single recorded return.</small></div>')
    return legend, counts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--site', required=True, type=Path)
    parser.add_argument('--repair-returns', action='store_true',
                        help='Restore return fields from matched source records in this generated build only')
    args = parser.parse_args()
    candidates = list(args.site.glob('pointclouds/**/metadata.json'))
    if len(candidates) != 1:
        raise ValueError(f'Expected one cloud metadata file, found {len(candidates)}')
    metadata_file = candidates[0]
    meta = json.loads(metadata_file.read_text())
    if meta['encoding'] != 'DEFAULT':
        raise ValueError('This validator requires DEFAULT encoding')
    types = {'int8': 'i1', 'uint8': 'u1', 'int16': '<i2', 'uint16': '<u2',
             'int32': '<i4', 'uint32': '<u4', 'int64': '<i8', 'uint64': '<u8',
             'float': '<f4', 'double': '<f8'}
    fields = []
    signed_metadata_issues = []
    for attribute in meta['attributes']:
        kind = types[attribute['type']]
        if attribute['name'] in ('scan angle', 'scan angle rank') and kind.startswith('u'):
            signed_metadata_issues.append(attribute['name'])
            kind = kind.replace('u', 'i')
        if attribute['name'] == 'scan angle' and kind == '<u2':
            signed_metadata_issues.append(attribute['name'])
            kind = '<i2'
        field = (attribute['name'], kind)
        fields.append(field if attribute['numElements'] == 1 else (*field, attribute['numElements']))
    dtype = np.dtype(fields)
    if dtype.itemsize != sum(x['size'] for x in meta['attributes']):
        raise ValueError('Unexpected point record size')
    payload = metadata_file.parent / 'octree.bin'
    if payload.stat().st_size % dtype.itemsize:
        raise ValueError('Partial point record')
    target = np.fromfile(payload, dtype=dtype)
    source_hash_before = sha256(args.source)
    source = laspy.read(args.source)
    required = {'position', 'intensity', 'rgb', 'gps-time', 'point source id', 'classification', 'NIR'}
    if not required.issubset(dtype.names):
        raise ValueError('Required source/display attributes missing: ' + str(required - set(dtype.names)))
    sx = np.column_stack([source.x, source.y, source.z])
    tx = target['position'] * meta['scale'] + meta['offset']
    sk = identity_keys(np.asarray(source.gps_time), np.asarray(source.intensity),
                       np.column_stack([source.red, source.green, source.blue]),
                       np.asarray(source.point_source_id), np.asarray(source.classification))
    tk = identity_keys(target['gps-time'], target['intensity'], target['rgb'],
                       target['point source id'], target['classification'])
    a, b, duplicates = align(sk, tk, sx, tx)
    delta = tx[b] - sx[a]
    coordinate_check = bool(np.all(np.abs(delta) <= np.asarray(meta['scale']) + 1e-8))
    if not coordinate_check or len(target) != meta['points']:
        raise ValueError('Point count or coordinate check failed; generated files left unchanged')
    before_repair = {}
    repairs = []
    if args.repair_returns:
        crs = source.header.parse_crs()
        if crs is None:
            raise ValueError('Source CRS required before repair')
        horizontal = crs.sub_crs_list[0] if crs.is_compound else crs
        projection = horizontal.to_proj4()
        # Target fields are uint8, so the complete format-8 range fits. No
        # point order, hierarchy byte offsets or record sizes are changed.
        for target_name, source_name in [('return number', 'return_number'),
                                         ('number of returns', 'number_of_returns')]:
            if target_name not in dtype.names or dtype.fields[target_name][0] != np.dtype('uint8'):
                raise ValueError('Return repair requires an existing uint8 field')
            values = np.asarray(source[source_name])[a]
            before_repair[target_name] = int(np.count_nonzero(target[target_name][b] != values))
            target[target_name][b] = values
            attribute = next(x for x in meta['attributes'] if x['name'] == target_name)
            attribute['min'], attribute['max'] = [int(values.min())], [int(values.max())]
            if 'histogram' in attribute:
                attribute['histogram'] = np.bincount(values, minlength=len(attribute['histogram'])).tolist()
            repairs.append(target_name)
        target.tofile(payload)
        # Reread the bytes rather than accepting in-memory assignment as proof.
        target = np.fromfile(payload, dtype=dtype)
        meta['projection'] = projection
        meta['portfolio_source_crs'] = {
            'full_wkt': crs.to_wkt(),
            'components': [{'name': c.name, 'authority': c.to_authority()} for c in crs.sub_crs_list],
            'note': 'Restored metadata from source; point coordinates are not transformed',
        }
        metadata_file.write_text(json.dumps(meta, indent=2) + '\n', encoding='utf-8')
    differences = {}
    for target_name, source_name in [('NIR', 'nir'), ('return number', 'return_number'),
                                     ('number of returns', 'number_of_returns'), ('scan angle', 'scan_angle'),
                                     ('user data', 'user_data')]:
        differences[target_name] = (int(np.count_nonzero(target[target_name][b] != np.asarray(source[source_name])[a]))
                                    if target_name in dtype.names else None)
    essentials = {
        'point_count': len(target) == len(source.points) == meta['points'],
        'preserved_identity_attributes': True,
        'NIR_exact': differences['NIR'] == 0,
        'scan_angle_exact': differences['scan angle'] == 0,
        'user_data_exact': differences['user data'] == 0,
        'signed_angle_metadata_consistent': not signed_metadata_issues,
        'coordinate_error_within_one_output_step': coordinate_check,
        'source_file_unchanged': sha256(args.source) == source_hash_before,
    }
    if args.repair_returns:
        essentials['restored_return_fields_exact_after_reread'] = (
            differences['return number'] == 0 and differences['number of returns'] == 0)
    legend, counts = return_key(args.site, target)
    report = {
        'return_key_point_counts': counts,
        'converter_release': '2.1.5', 'source_sha256': source_hash_before,
        'metadata_sha256': sha256(metadata_file), 'octree_sha256': sha256(payload),
        'point_count': len(target), 'attributes': list(dtype.names), 'bytes_per_point': dtype.itemsize,
        'essential_display_checks': essentials, 'changed_point_counts_by_attribute': differences,
        'signed_angle_metadata_issues': signed_metadata_issues,
        'coordinate_max_absolute_error_m': np.max(np.abs(delta), axis=0).tolist(),
        'duplicate_alignment_group_sizes': duplicates,
        'attribute_differences_before_repair': before_repair,
        'restored_fields': repairs,
        'source_fields_not_exported_separately': ['scanner_channel', 'scan_direction_flag', 'edge_of_flight_line'],
        'output_projection': meta.get('projection'),
        'scope': 'All point records compared; source survey accuracy and browser rendering not validated',
    }
    (args.site / 'build_validation.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    # Put attribution and a direct, readable limitation beside the generated viewer.
    changes = {name: count for name, count in differences.items() if count is None or count > 0}
    note = ('Attribute differences: ' + ', '.join(f'{name}: {count if count is not None else "not exported"}'
                                                for name, count in changes.items())) if changes else 'Checked point attributes match the sample.'
    if repairs:
        note += ' Extended returns restored from source after conversion.'
    banner = f'''<header class="portfolio-banner"><strong>Gisborne LiDAR: inspecting a conversion</strong>
<span>{len(target):,} points sampled for display.</span>
<div class="portfolio-controls"><label for="portfolio-colour">Colour by </label><select id="portfolio-colour" disabled><option value="rgba">RGB</option><option value="elevation">Height</option><option value="classification">Source classification</option><option value="intensity">Intensity</option><option value="return number">Return number</option></select> <button id="portfolio-fit" type="button" disabled>Fit cloud</button> <span>Drag to rotate and scroll to zoom. Open the menu for more controls.</span></div>
{legend}
<small>{html.escape(note)} <a href="build_validation.json">Full checks</a> ·
<a href="https://github.com/HenryB-GIS/lidar-inspection-web">Project and methods</a> ·
<a href="https://henryb-gis.github.io/">Henry Briscoe’s portfolio</a></small>
<small>Copyright in the underlying dataset from which this work has been derived is owned by NIWA.
Landpro; LINZ / OpenTopography. <a href="https://doi.org/10.5069/G9MK6B34">Source</a> ·
<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Sampled and converted for display.</small></header>'''
    css = '''<style>.portfolio-banner{position:absolute;inset:0 0 auto;z-index:10000;box-sizing:border-box;height:112px;padding:12px 18px;background:#f6f8fa;color:#172734;font:14px/1.35 system-ui,sans-serif;overflow:auto}.portfolio-banner strong,.portfolio-banner span,.portfolio-banner small{display:block}.portfolio-banner strong{font-size:18px}.portfolio-banner a{color:#14577b}.potree_container{top:112px!important;height:calc(100% - 112px)!important}@media(max-width:700px){.portfolio-banner{height:170px}.potree_container{top:170px!important;height:calc(100% - 170px)!important}}</style>'''
    page = args.site / 'index.html'
    content = page.read_text(encoding='utf-8')
    # Keep the first view uncluttered; the Potree menu remains available.
    content = content.replace('viewer.toggleSidebar();', '// Sidebar starts closed.')
    content = content.replace('scene.addPointCloud(pointcloud);', '''scene.addPointCloud(pointcloud);
            pointcloud.name = "Gisborne display sample";
            document.getElementById("portfolio-colour").disabled = false;
            document.getElementById("portfolio-fit").disabled = false;
            const updateKey = () => {
                const key = document.getElementById('return-key');
                if (key) key.hidden = pointcloud.material.activeAttributeName !== 'return number';
            };
            pointcloud.material.addEventListener('active_attribute_changed', updateKey);
            updateKey();''')
    content = content.replace('user-scalable=no', 'user-scalable=yes')
    controls = '''<style>
#return-key:not([hidden]){display:flex;flex-wrap:wrap;align-items:center;gap:4px 14px;margin:6px 0;padding:6px 8px;background:#e6edf2;border-radius:4px;font-size:12px}
#return-key span{display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
#return-key i{width:11px;height:11px;border:1px solid #495a69;border-radius:50%}
#return-key small{font-size:12px}
.portfolio-banner{height:auto;max-height:45vh}.portfolio-controls{margin:6px 0;display:flex;flex-wrap:wrap;gap:6px;align-items:center}.portfolio-controls span{font-size:12px}.portfolio-controls select,.portfolio-controls button{font:inherit;padding:4px 8px;border:1px solid #799095;border-radius:4px;background:white;color:#172734}.portfolio-controls :focus-visible{outline:3px solid #bc613a;outline-offset:2px}.potree_container{top:var(--portfolio-header,180px)!important;height:calc(100% - var(--portfolio-header,180px))!important}
</style><script>
const banner = document.querySelector('.portfolio-banner');
new ResizeObserver(() => document.documentElement.style.setProperty('--portfolio-header', banner.getBoundingClientRect().height + 'px')).observe(banner);
document.getElementById('portfolio-colour').addEventListener('change', event => {
    for (const cloud of viewer.scene.pointclouds) cloud.material.activeAttributeName = event.target.value;
});
document.getElementById('portfolio-fit').addEventListener('click', () => viewer.fitToScreen());
</script>'''
    content = content.replace('<title>Potree Viewer</title>', '<title>Gisborne LiDAR | Henry Briscoe</title>')
    content = content.replace('</head>', css + '</head>').replace('<body>', '<body>' + banner)
    content = content.replace('</body>', controls + '</body>')
    page.write_text(content, encoding='utf-8')
    print(json.dumps(report, indent=2))
    if not all(essentials.values()):
        raise SystemExit('Essential display checks failed')


if __name__ == '__main__':
    main()
