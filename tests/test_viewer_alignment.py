import sys
from pathlib import Path
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from compare_archived_viewer import align


class AlignmentTests(unittest.TestCase):
    def test_reordering_and_duplicate_attribute_key(self):
        source_keys = np.array([1, 2, 2])
        target_keys = np.array([2, 1, 2])
        source_xyz = np.array([[0, 0, 0], [1, 0, 0], [3, 0, 0]])
        target_xyz = np.array([[3.001, 0, 0], [0, 0, 0], [1, 0, 0]])
        a, b, duplicates = align(source_keys, target_keys, source_xyz, target_xyz)
        self.assertEqual(duplicates, [2])
        self.assertTrue(np.all(np.abs(source_xyz[a] - target_xyz[b]) < .002))

    def test_missing_identity_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'multisets differ'):
            align(np.array([1]), np.array([2]), np.zeros((1, 3)), np.zeros((1, 3)))

    def test_ambiguous_duplicate_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Ambiguous'):
            align(np.array([1, 1]), np.array([1, 1]), np.zeros((2, 3)), np.zeros((2, 3)))


if __name__ == '__main__':
    unittest.main()
