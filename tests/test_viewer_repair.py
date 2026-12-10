"""Exercise repair against reordered binary records, including refusal paths."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

import laspy
import numpy as np
from pyproj import CRS

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from verify_viewer_build import main


class ViewerRepairTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.source = root / 'source.las'
        self.site = root / 'site'
        cloud = self.site / 'pointclouds' / 'sample'
        cloud.mkdir(parents=True)
        self.payload = cloud / 'octree.bin'
        self.metadata = cloud / 'metadata.json'
        header = laspy.LasHeader(point_format=8, version='1.4')
        header.scales = [.001, .001, .001]
        header.add_crs(CRS.from_epsg(2193))
        source = laspy.LasData(header)
        source.x, source.y, source.z = [1., 2., 3.], [4., 5., 6.], [7., 8., 9.]
        source.gps_time = [300., 100., 200.]
        source.return_number = [12, 8, 1]
        source.number_of_returns = [12, 10, 1]
        source.nir = [200, 300, 400]
        source.scan_angle = [-100, 0, 100]
        source.write(self.source)
        self.source_bytes = self.source.read_bytes()
        self.dtype = np.dtype([
            ('position', '<i4', 3), ('intensity', '<u2'),
            ('return number', 'u1'), ('number of returns', 'u1'),
            ('classification', 'u1'), ('user data', 'u1'),
            ('scan angle', '<i2'), ('point source id', '<u2'),
            ('gps-time', '<f8'), ('rgb', '<u2', 3), ('NIR', '<u2')])
        target = np.zeros(3, dtype=self.dtype)
        order = np.array([2, 0, 1])
        target['position'] = np.column_stack([source.X, source.Y, source.Z])[order]
        target['gps-time'] = np.asarray(source.gps_time)[order]
        target['NIR'] = np.asarray(source.nir)[order]
        target['scan angle'] = np.asarray(source.scan_angle)[order]
        target['return number'] = [1, 7, 6]
        target['number of returns'] = [1, 7, 7]
        target.tofile(self.payload)
        types = {'i4': 'int32', 'u2': 'uint16', 'u1': 'uint8', 'i2': 'int16', 'f8': 'double'}
        attributes = []
        for name in self.dtype.names:
            dtype = self.dtype.fields[name][0]
            attributes.append({'name': name, 'size': dtype.itemsize,
                               'type': types[dtype.base.str[1:]],
                               'numElements': int(np.prod(dtype.shape)) if dtype.shape else 1,
                               'min': [0], 'max': [7]})
        self.metadata.write_text(json.dumps({'encoding': 'DEFAULT', 'points': 3,
            'scale': [.001]*3, 'offset': [0]*3, 'attributes': attributes}), encoding='utf-8')
        (self.site / 'index.html').write_text('<html><head></head><body></body></html>', encoding='utf-8')

    def run_repair(self):
        with patch.object(sys, 'argv', ['verify', '--source', str(self.source),
                                      '--site', str(self.site), '--repair-returns']):
            with contextlib.redirect_stdout(io.StringIO()):
                main()

    def test_repair_uses_alignment_and_preserves_other_bytes(self):
        before = np.fromfile(self.payload, dtype=self.dtype)
        self.run_repair()
        after = np.fromfile(self.payload, dtype=self.dtype)
        np.testing.assert_array_equal(after['return number'], [1, 12, 8])
        np.testing.assert_array_equal(after['number of returns'], [1, 12, 10])
        for name in self.dtype.names:
            if name not in ('return number', 'number of returns'):
                np.testing.assert_array_equal(before[name], after[name])
        self.assertEqual(self.source.read_bytes(), self.source_bytes)
        report = json.loads((self.site / 'build_validation.json').read_text())
        self.assertTrue(all(report['essential_display_checks'].values()))
        self.assertEqual(report['attribute_differences_before_repair']['return number'], 2)
        meta = json.loads(self.metadata.read_text())
        self.assertTrue(meta['projection'])
        self.assertEqual(next(a for a in meta['attributes'] if a['name'] == 'return number')['max'], [12])

    def test_coordinate_mismatch_refuses_repair_without_writing(self):
        target = np.fromfile(self.payload, dtype=self.dtype)
        target['position'][0, 0] += 1000
        target.tofile(self.payload)
        before = self.payload.read_bytes()
        with self.assertRaisesRegex(ValueError, 'coordinate check failed'):
            self.run_repair()
        self.assertEqual(self.payload.read_bytes(), before)
        self.assertEqual(self.source.read_bytes(), self.source_bytes)

    def test_identity_mismatch_refuses_repair_without_writing(self):
        target = np.fromfile(self.payload, dtype=self.dtype)
        target['gps-time'][0] += 1
        target.tofile(self.payload)
        before = self.payload.read_bytes()
        with self.assertRaisesRegex(ValueError, 'multisets differ'):
            self.run_repair()
        self.assertEqual(self.payload.read_bytes(), before)


if __name__ == '__main__':
    unittest.main()
