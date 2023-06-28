import unittest
import math
from main import GlobeRect, Region, RegionCondition, example_region_conditions, densest, project_condition


class MyTests(unittest.TestCase):

    def test_GlobeRectExistence(self):
        GlobeRect(3.0,4.0,5.0,6.0)

    def test_Region_existence(self):
        gr1 = GlobeRect(3.0,4.0,5.0,6.0)
        r1 = Region(gr1, "bogo", "ocean")

    def test_RegionCondition_existence(self):
        gr1 = GlobeRect(3.0, 4.0, 5.0, 6.0)
        r1 = Region(gr1, "bogo", "ocean")
        rc1 = RegionCondition(r1, 2000, 1, 0.00)

    def test_example_region_conditions(self):
        self.assertEqual(len(example_region_conditions),4)
        for rc in example_region_conditions:
            self.assertEqual(type(rc),RegionCondition)

if (__name__ == '__main__'):
    unittest.main()
