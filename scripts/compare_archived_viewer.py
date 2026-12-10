"""Compare the recovered, uncompressed Potree 2.0 Gisborne output with its LAZ source.

Focused on the archived 35-byte point layout, not a general Potree decoder.
Only aggregate evidence is written. All input files are read only.
"""
import argparse
import hashlib
import itertools
import json
from pathlib import Path
import struct

import laspy
import numpy as np


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def identity_keys(gps, intensity, rgb, source_id, classification):
    return np.rec.fromarrays([gps, intensity, rgb[:, 0], rgb[:, 1], rgb[:, 2],
                              source_id, classification],
                             names='gps,intensity,r,g,b,source_id,classification')


def align(source_keys, target_keys, source_xyz, target_xyz):
    """Align preserved attribute keys, resolving small duplicate groups by position."""
    a, b = np.argsort(source_keys), np.argsort(target_keys)
    if not np.array_equal(source_keys[a], target_keys[b]):
        raise ValueError('Preserved attribute-key multisets differ')
    keys, starts, sizes = np.unique(source_keys[a], return_index=True, return_counts=True)
    duplicate_groups = []
    for start, size in zip(starts[sizes > 1], sizes[sizes > 1]):
        if size > 7:
            raise ValueError('Duplicate group too large for this focused matcher')
        choices = []
        for perm in itertools.permutations(b[start:start + size]):
            delta = source_xyz[a[start:start + size]] - target_xyz[list(perm)]
            choices.append((float(np.sum(delta ** 2)), perm))
        choices.sort(key=lambda item: item[0])
        if len(choices) > 1 and np.isclose(choices[0][0], choices[1][0], rtol=0, atol=1e-12):
            raise ValueError('Ambiguous duplicate-group position match')
        b[start:start + size] = choices[0][1]
        duplicate_groups.append(int(size))
    return a, b, duplicate_groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--viewer-cloud', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    if args.output.resolve() == args.source.resolve() or args.output.suffix.lower() != '.json':
        raise ValueError('Choose a separate JSON output')
    paths = {name: args.viewer_cloud / name for name in ('metadata.json', 'hierarchy.bin', 'octree.bin')}
    meta = json.loads(paths['metadata.json'].read_text(encoding='utf-8'))
    expected_names = ['position', 'intensity', 'return number', 'number of returns', 'classification',
                      'scan angle rank', 'user data', 'point source id', 'gps-time', 'rgb']
    if (meta['encoding'] != 'DEFAULT' or [a['name'] for a in meta['attributes']] != expected_names
            or [a['size'] for a in meta['attributes']] != [12, 2, 1, 1, 1, 1, 1, 2, 8, 6]):
        raise ValueError('Unexpected archived point layout')
    # Scan-angle rank is a signed LAS field; archived metadata incorrectly says uint8.
    dtype = np.dtype([('pos', '<i4', 3), ('intensity', '<u2'), ('ret', 'u1'), ('nret', 'u1'),
                      ('classification', 'u1'), ('angle', 'i1'), ('user', 'u1'), ('source_id', '<u2'),
                      ('gps', '<f8'), ('rgb', '<u2', 3)])
    if paths['octree.bin'].stat().st_size % dtype.itemsize:
        raise ValueError('Partial point record')
    target = np.fromfile(paths['octree.bin'], dtype=dtype)
    nodes = list(struct.iter_unpack('<BBIQQ', paths['hierarchy.bin'].read_bytes()))
    if any(n[0] == 2 for n in nodes):
        raise ValueError('Proxy hierarchy nodes require a more general decoder')
    ranges = sorted((n[3], n[3] + n[4]) for n in nodes if n[4])
    contiguous = (ranges[0][0] == 0 and ranges[-1][1] == paths['octree.bin'].stat().st_size
                  and all(a[1] == b[0] for a, b in zip(ranges, ranges[1:])))
    if not contiguous or any(n[4] != n[2] * dtype.itemsize for n in nodes):
        raise ValueError('Hierarchy does not partition the point payload')
    source = laspy.read(args.source)
    if source.point_format.id != 8:
        raise ValueError('Expected format-8 source')
    source_xyz = np.column_stack([source.x, source.y, source.z])
    target_xyz = target['pos'] * meta['scale'] + meta['offset']
    source_keys = identity_keys(np.asarray(source.gps_time), np.asarray(source.intensity),
                                np.column_stack([source.red, source.green, source.blue]),
                                np.asarray(source.point_source_id), np.asarray(source.classification))
    target_keys = identity_keys(target['gps'], target['intensity'], target['rgb'],
                                target['source_id'], target['classification'])
    a, b, duplicates = align(source_keys, target_keys, source_xyz, target_xyz)
    delta = target_xyz[b] - source_xyz[a]
    ret, nret = np.asarray(source.return_number)[a], np.asarray(source.number_of_returns)[a]
    observed_ret, observed_nret = target['ret'][b], target['nret'][b]
    expected_ret = np.where(nret > 7, np.where(ret == nret, 7, np.minimum(ret, 6)), ret)
    angle = np.asarray(source.scan_angle)[a] * .006
    rounded_angle = np.sign(angle) * np.floor(np.abs(angle) + .5)
    checks = {
        'point_count_agrees_source_payload_metadata_hierarchy': len(source.points) == len(target) == meta['points'] == sum(n[2] for n in nodes),
        'hierarchy_partitions_payload': contiguous,
        'preserved_attribute_key_multisets_equal': True,
        'user_data_equal': bool(np.array_equal(np.asarray(source.user_data)[a], target['user'][b])),
        'number_of_returns_equals_source_capped_at_7': bool(np.array_equal(observed_nret, np.minimum(nret, 7))),
        'return_number_matches_observed_remapping': bool(np.array_equal(observed_ret, expected_ret)),
        'scan_angle_matches_nearest_degree_half_away_from_zero': bool(np.array_equal(rounded_angle, target['angle'][b])),
        'coordinate_errors_within_one_output_step': bool(np.all(np.abs(delta) <= np.asarray(meta['scale']) + 1e-8)),
    }
    result = {
        'audit_date': '2026-12-10', 'source_sha256': sha256(args.source),
        'archived_files': {name: {'bytes': p.stat().st_size, 'sha256': sha256(p)} for name, p in paths.items()},
        'scope': 'Every point in the recovered original viewer output; not a new viewer build or browser test',
        'point_count': len(target), 'hierarchy_nodes': len(nodes), 'bytes_per_point': dtype.itemsize,
        'alignment_key': ['gps_time', 'intensity', 'red', 'green', 'blue', 'point_source_id', 'classification'],
        'duplicate_key_group_sizes': duplicates,
        'duplicate_resolution': 'Unique minimum squared coordinate-distance assignment within each small group',
        'checks': checks,
        'coordinate_max_absolute_error_m': np.max(np.abs(delta), axis=0).tolist(),
        'coordinate_max_euclidean_error_m': float(np.max(np.linalg.norm(delta, axis=1))),
        'coordinate_rms_euclidean_error_m': float(np.sqrt(np.mean(np.sum(delta ** 2, axis=1)))),
        'return_number_changed_points': int(np.count_nonzero(ret != observed_ret)),
        'number_of_returns_changed_points': int(np.count_nonzero(nret != observed_nret)),
        'return_mapping': 'If original number_of_returns > 7: final return becomes 7, other returns are min(original_return, 6); otherwise unchanged',
        'scan_angle_max_absolute_change_degrees': float(np.max(np.abs(angle - target['angle'][b]))),
        'nir_present_in_source_nonzero_count': int(np.count_nonzero(source.nir)),
        'nir_field_present_in_viewer': any('nir' in x['name'].lower() for x in meta['attributes']),
        'viewer_projection_metadata': meta.get('projection'),
        'scan_angle_metadata_type': next(x['type'] for x in meta['attributes'] if x['name'] == 'scan angle rank'),
        'scan_angle_payload_interpretation': 'Signed int8 per legacy LAS scan-angle-rank field; metadata uint8 is inconsistent with its negative bounds',
        'limits': ['Matching stored values does not establish survey accuracy.',
                   'Changes are measured across the complete source-to-viewer chain; intermediate converted LAZ is absent.',
                   'The browser renderer may apply additional transformations; it has not been visually checked.'],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'points': len(target), 'checks': checks, 'return_changes': result['return_number_changed_points'],
                      'max_coordinate_errors_m': result['coordinate_max_absolute_error_m']}, indent=2))
    if not all(checks.values()):
        raise SystemExit('Comparison check failed; inspect saved evidence')


if __name__ == '__main__':
    main()
