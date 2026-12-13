"""Inspect every Gisborne point and preflight a legacy-format conversion.

This program writes only an aggregate JSON audit. It never writes a cloud.
"""
import argparse
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import platform

import laspy
import numpy as np


def histogram(values):
    keys, counts = np.unique(np.asarray(values), return_counts=True)
    return {str(k): int(n) for k, n in zip(keys.tolist(), counts.tolist())}


def legacy_risks(cloud):
    """Standard format-8 to format-3 limits, without custom extra dimensions."""
    if cloud.point_format.id != 8:
        raise ValueError('This focused preflight expects point format 8')
    return {
        'return_number_exceeds_7': int(np.count_nonzero(cloud.return_number > 7)),
        'number_of_returns_exceeds_7': int(np.count_nonzero(cloud.number_of_returns > 7)),
        'classification_exceeds_31': int(np.count_nonzero(cloud.classification > 31)),
        'nonzero_nir_without_standard_target_field': int(np.count_nonzero(cloud.nir)),
        'nonzero_overlap_without_standard_target_field': int(np.count_nonzero(cloud.overlap)),
        'nonzero_scanner_channel_without_standard_target_field': int(np.count_nonzero(cloud.scanner_channel)),
        # Format 8 uses 0.006-degree units; format 3 uses integer-degree rank.
        # Integer arithmetic avoids floating-point equality artefacts.
        'scan_angle_not_exact_integer_degrees': int(np.count_nonzero(
            (np.asarray(cloud.scan_angle, dtype=np.int64) * 3) % 500)),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    source, output = args.source.resolve(), args.output.resolve()
    if output == source or output.suffix.lower() != '.json':
        raise ValueError('Choose a separate JSON output file')
    digest_before = hashlib.sha256(source.read_bytes()).hexdigest()
    cloud = laspy.read(source)
    count = len(cloud.points)
    if not count:
        raise ValueError('Empty cloud')
    dims = list(cloud.point_format.dimension_names)
    minima = [float(np.min(cloud[x])) for x in ('x', 'y', 'z')]
    maxima = [float(np.max(cloud[x])) for x in ('x', 'y', 'z')]
    checks = {
        'decoded_count_matches_header': count == cloud.header.point_count,
        'finite_coordinates': all(bool(np.isfinite(cloud[x]).all()) for x in ('x', 'y', 'z')),
        'minimum_bounds_match_header': bool(np.allclose(minima, cloud.header.mins, atol=1e-8, rtol=0)),
        'maximum_bounds_match_header': bool(np.allclose(maxima, cloud.header.maxs, atol=1e-8, rtol=0)),
        'return_number_between_1_and_number_of_returns': bool(np.all(
            (np.asarray(cloud.return_number) >= 1) &
            (np.asarray(cloud.return_number) <= np.asarray(cloud.number_of_returns)))),
    }
    risks = legacy_risks(cloud)
    crs = cloud.header.parse_crs()
    # This explicitly records the behaviour of the installed conversion library.
    # It is an in-memory probe only; successful conversion would not imply safety.
    try:
        converted = laspy.convert(cloud, point_format_id=3, file_version='1.2')
        probe = {'status': 'returned_in_memory', 'point_count': len(converted.points),
                 'note': 'No file written; conversion success is not a preservation check'}
    except (ValueError, OverflowError) as error:
        probe = {'status': 'rejected', 'exception': type(error).__name__, 'message': str(error)}
    digest_after = hashlib.sha256(source.read_bytes()).hexdigest()
    checks['source_file_hash_unchanged'] = digest_before == digest_after
    result = {
        'audit_date': '2026-12-10', 'source_filename': source.name, 'source_sha256': digest_before,
        'scope': 'All point records decoded; aggregate format-compatibility audit, not an accuracy assessment',
        'versions': {'python': platform.python_version(), 'laspy': laspy.__version__,
                     'numpy': np.__version__, 'lazrs': version('lazrs')},
        'source_version': str(cloud.header.version), 'source_point_format': cloud.point_format.id,
        'decoded_point_count': count, 'dimensions': dims,
        'record_bounds': {'min': minima, 'max': maxima}, 'checks': checks,
        'classification_counts': histogram(cloud.classification),
        'return_number_counts': histogram(cloud.return_number),
        'number_of_returns_counts': histogram(cloud.number_of_returns),
        'nir_range': [int(np.min(cloud.nir)), int(np.max(cloud.nir))],
        'scan_angle_degrees_range': [float(np.min(cloud.scan_angle) * .006),
                                    float(np.max(cloud.scan_angle) * .006)],
        'crs_name': crs.name if crs else None,
        'crs_components': [{'name': sub.name, 'authority': sub.to_authority()}
                           for sub in crs.sub_crs_list] if crs else [],
        'target': 'LAS 1.2 point format 3, standard dimensions only',
        'legacy_risks': risks, 'laspy_conversion_probe': probe,
        'decision': 'Keep the LAS 1.4 format-8 source; do not silently clamp returns or discard NIR for a viewer',
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({'points': count, 'checks': checks, 'legacy_risks': risks, 'probe': probe}, indent=2))
    if not all(checks.values()):
        raise SystemExit('One or more integrity checks failed; inspect saved JSON')


if __name__ == '__main__':
    main()
