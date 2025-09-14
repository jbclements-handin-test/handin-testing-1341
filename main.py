from typing import *
from dataclasses import dataclass
import unittest
import math
import sys
sys.setrecursionlimit(10**6)

calpoly_email_addresses = ["gphilbri@calpoly.edu"]

@dataclass(frozen=True)
class GlobeRect:
    lo_lat : float
    hi_lat : float
    west_long : float
    east_long : float

# must be "ocean", "mountains", "forest", or "other" 
Terrain : TypeAlias = str

@dataclass(frozen=True)
class Region:
    rect : GlobeRect
    name : str
    terrain : Terrain

# tons of greenhouse gas emissions (tons of CO2 equivalent) per year
GHG_Rate : TypeAlias = float

@dataclass(frozen=True)
class RegionCondition:
    region : Region
    year : int
    pop : int
    ghg_rate : GHG_Rate
    
    
year_of_interest = 2022
    
# estimate the GHG_Rate for the given number of US citizens in 'year_of_interest'.
def us_ghg_by_population( us_citizens ):
    total_annual = 6.343e9
    total_us_population = 333.3e6    
    return ( us_citizens / total_us_population ) * total_annual
    
pop_dallas = 1.303e6
rect_dallas = GlobeRect(  lo_lat=32.26, hi_lat=33.42, west_long=-97.47, east_long=-96.36 )
rc_dallas = RegionCondition(
    Region( rect_dallas, "Dallas", "mountains" ),
    year_of_interest,
    pop_dallas,
    us_ghg_by_population( pop_dallas ) )
    
pop_los_angeles = 3.833e6
rect_los_angeles = GlobeRect( lo_lat=33.52, hi_lat=34.33, west_long=-118.6, east_long=-117.26 )
rc_los_angeles = RegionCondition(
    Region( rect_los_angeles, "Los Angeles", "other" ),
    year_of_interest,
    pop_los_angeles,
    us_ghg_by_population( pop_los_angeles ) )
    
rect_atlantic = GlobeRect( lo_lat=12.26, hi_lat = 42.62, west_long = -58.22, east_long = -19.62 )
rc_atlantic = RegionCondition(
    Region( rect_atlantic, "Atlantic", "ocean" ),
    year_of_interest,
    0,
    0 )
    
pop_slo = 48498
rect_slo = GlobeRect( lo_lat=35.23, hi_lat=35.316, west_long=-120.69, east_long=-120.63 )
rc_slo = RegionCondition(
    Region( rect_slo, "San Luis Obispo", "mountains" ),
    year_of_interest,
    pop_slo,
    us_ghg_by_population( pop_slo ) )
    
example_region_conditions = [ rc_dallas, rc_los_angeles, rc_atlantic, rc_slo ]

# put all test cases in the "Tests" class.
class Tests(unittest.TestCase):
    def test_example_1(self):
        self.assertEqual(14,14)


if (__name__ == '__main__'):
    unittest.main()
