"""Create a deterministic, attributed display sample while preserving format 8.

The original is never changed. This is a new portfolio display derivative,
not the complete coursework cloud or a statistically weighted analysis sample.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path

import laspy
import numpy as np


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--output', type=Path, default=Path('data/gisborne_sample.laz'))
    parser.add_argument('--manifest', type=Path, default=Path('evidence/sample_manifest.json'))
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        raise ValueError('Never overwrite source')
    source_hash = sha256(args.source)
    source = laspy.read(args.source)
    if source.point_format.id != 8 or len(source.points) < 80000:
        raise ValueError('Expected the Gisborne format-8 source with at least 80,000 points')
    seed = 20261210
    chosen = np.random.default_rng(seed).choice(len(source.points), size=80000, replace=False)
    # Keep rare/extended-format examples useful for checking the conversion.
    forced = np.flatnonzero((np.asarray(source.classification) == 18)
                           | (np.asarray(source.number_of_returns) == 12))
    indices = np.unique(np.concatenate([chosen, forced]))
    sample = laspy.LasData(copy.deepcopy(source.header))
    sample.points = source.points[indices].copy()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    sample.write(args.output)
    reread = laspy.read(args.output)
    checks = {
        'point_records_exact_after_laz_roundtrip': bool(np.array_equal(sample.points.array, reread.points.array)),
        'crs_equal_after_roundtrip': source.header.parse_crs() == reread.header.parse_crs(),
        'scales_equal': bool(np.array_equal(source.header.scales, reread.header.scales)),
        'offsets_equal': bool(np.array_equal(source.header.offsets, reread.header.offsets)),
        'source_unchanged': sha256(args.source) == source_hash,
        'source_dimensions_preserved': list(source.point_format.dimension_names) == list(reread.point_format.dimension_names),
    }
    manifest = {
        'created': '2026-12-10', 'source_sha256': source_hash, 'source_points': len(source.points),
        'sample_file': args.output.name, 'sample_sha256': sha256(args.output),
        'sample_points': len(reread.points), 'sample_bytes': args.output.stat().st_size,
        'method': '80,000 points sampled without replacement, plus all class-18 and number-of-returns-12 records; indices sorted',
        'purpose': 'Browser display and format-compatibility check; not a weighted survey sample',
        'random_generator': 'NumPy default_rng (PCG64)', 'seed': seed,
        'numpy_version': np.__version__, 'laspy_version': laspy.__version__,
        'forced_indices_count': len(forced),
        'sorted_source_indices_sha256': hashlib.sha256(indices.astype('<i8').tobytes()).hexdigest(),
        'las_version': str(reread.header.version), 'point_format': reread.point_format.id,
        'dimensions': list(reread.point_format.dimension_names), 'checks': checks,
        'source_dataset_doi': 'https://doi.org/10.5069/G9MK6B34',
        'data_license': 'https://creativecommons.org/licenses/by/4.0/',
        'attribution': 'Copyright in the underlying dataset from which this work has been derived is owned by NIWA',
    }
    args.manifest.parent.mkdir(parents=True, exist_ok=True)
    args.manifest.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    print(json.dumps({k: manifest[k] for k in ('sample_points', 'sample_bytes', 'checks')}, indent=2))
    if not all(checks.values()):
        raise SystemExit('Sample preservation check failed')


if __name__ == '__main__':
    main()
