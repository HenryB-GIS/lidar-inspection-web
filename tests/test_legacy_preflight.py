import sys
from pathlib import Path
import unittest

import laspy

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from audit_gisborne import legacy_risks


class PreflightTests(unittest.TestCase):
    def cloud(self):
        cloud = laspy.create(point_format=8, file_version='1.4')
        cloud.points = laspy.ScaleAwarePointRecord.zeros(3, header=cloud.header)
        return cloud

    def test_return_and_classification_boundaries(self):
        cloud = self.cloud()
        cloud.return_number = [1, 7, 8]
        cloud.number_of_returns = [7, 8, 12]
        cloud.classification = [2, 31, 32]
        risks = legacy_risks(cloud)
        self.assertEqual(risks['return_number_exceeds_7'], 1)
        self.assertEqual(risks['number_of_returns_exceeds_7'], 2)
        self.assertEqual(risks['classification_exceeds_31'], 1)

    def test_nonzero_fields_and_angle_precision(self):
        cloud = self.cloud()
        cloud.nir = [0, 1, 65535]
        cloud.overlap = [0, 1, 0]
        cloud.scanner_channel = [0, 0, 3]
        cloud.scan_angle = [-500, 0, 1]  # -3 degrees, zero, 0.006 degrees
        risks = legacy_risks(cloud)
        self.assertEqual(risks['nonzero_nir_without_standard_target_field'], 2)
        self.assertEqual(risks['nonzero_overlap_without_standard_target_field'], 1)
        self.assertEqual(risks['nonzero_scanner_channel_without_standard_target_field'], 1)
        self.assertEqual(risks['scan_angle_not_exact_integer_degrees'], 1)

    def test_wrong_input_format_rejected(self):
        with self.assertRaisesRegex(ValueError, 'format 8'):
            legacy_risks(laspy.create(point_format=3, file_version='1.2'))


if __name__ == '__main__':
    unittest.main()
