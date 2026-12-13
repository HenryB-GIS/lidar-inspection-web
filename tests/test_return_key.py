import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from verify_viewer_build import return_key


class ReturnKeyTests(unittest.TestCase):
    def test_only_describe_a_known_colour_rule(self):
        points = np.array([(1, 1), (1, 2), (2, 2), (2, 12), (12, 12)],
                          dtype=[('return number', 'u1'), ('number of returns', 'u1')])
        with tempfile.TemporaryDirectory() as folder:
            site = Path(folder)
            loader = site / 'libs/potree/potree.js'
            loader.parent.mkdir(parents=True)
            self.assertEqual(return_key(site, points), ('', {}))
            fragment = """vec3 getReturnNumber(){
                if(numberOfReturns == 1.0){return vec3(1.0, 1.0, 0.0);}
                else{
                    if(returnNumber == 1.0){return vec3(1.0, 0.0, 0.0);}
                    else if(returnNumber == numberOfReturns){return vec3(0.0, 0.0, 1.0);}
                    else{return vec3(0.0, 1.0, 0.0);}
                }
            }
            #elif defined color_type_return_number
                color = getReturnNumber();"""
            loader.write_text(fragment, encoding='utf-8')
            markup, counts = return_key(site, points)
            self.assertEqual(counts, {'Only': 1, 'First': 1, 'Intermediate': 1, 'Last': 2})
            self.assertIn('Last 2', markup)
            self.assertIn('hidden', markup)
            bad = points.copy()
            bad[0] = (2, 1)
            self.assertEqual(return_key(site, bad), ('', {}))
            loader.write_text(fragment.replace('1.0, 1.0, 0.0', '1.0, 0.0, 1.0'), encoding='utf-8')
            self.assertEqual(return_key(site, points), ('', {}))
