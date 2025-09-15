from typing import *
from dataclasses import dataclass
import unittest
import math
import sys

from globerect import *
sys.setrecursionlimit(10**6)

calpoly_email_addresses = ["gphilbri@calpoly.edu"]

# must be "ocean", "mountains", "forest", or "other" 
Terrain : TypeAlias = str
Name : TypeAlias = str

@dataclass(frozen=True)
class Region:
    rect : GlobeRect
    name : Name
    terrain : Terrain

# tons of greenhouse gas emissions (tons of CO2 equivalent) per year
GHG : TypeAlias = float

@dataclass(frozen=True)
class RegionCondition:
    region : Region
    year : int
    pop : int
    ghg_rate : GHG
        
year_of_interest = 2022
    
# estimate the GHG_Rate for the given number of US citizens in 'year_of_interest'.
def us_ghg_by_population( us_citizens ):
    total_annual = 6.343e9
    total_us_population = 333.3e6    
    return ( us_citizens / total_us_population ) * total_annual
    
pop_dallas = int(1.303e6)
rect_dallas = GlobeRect(  lo_lat=32.26, hi_lat=33.42, west_long=-97.47, east_long=-96.36 )
rc_dallas = RegionCondition(
    Region( rect_dallas, "Dallas", "mountains" ),
    year_of_interest,
    pop_dallas,
    us_ghg_by_population( pop_dallas ) )
    
pop_los_angeles = int(3.833e6)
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
        
# Return the greenhouse gas emissions per person per year within 'rc'.
def emissions_per_capita( rc : RegionCondition ) -> GHG:
    if rc.pop == 0:
        raise ValueError( "Zero population in this region." )
    else:
        return rc.ghg_rate / rc.pop

# from https://en.wikipedia.org/wiki/Spherical_cap
# Return the area of a spherical cap of a sphere with radius 'r' and the cap's extent given
# by 'phi' in [0,pi]
def spherical_cap_area( r : float, phi : Radians ) -> float:
    h = r * ( 1 - math.cos( phi ) )
    return 2 * math.pi * r * h

# in km, average
radius_earth = 6371

KmSquared : TypeAlias = float

# Find the area of a spherical cap of the earth centered at the north pole and
# extending southward toward the given 'lat' in [90,-90]
def earth_cap_area( lat : Degrees ) -> KmSquared:
    deg_from_north = 90 - lat
    phi = math.radians( deg_from_north )
    return spherical_cap_area( radius_earth, phi )

# Return the area of a sphere with radius 'r'
def area_of_sphere( r : float ) -> float:
    return 4 * math.pi * ( r ** 2 )

# Return the area of 'rect'
def area( rect : GlobeRect ) -> KmSquared:
    r = radius_earth    
    # find a ring area based on the difference between two spherical caps
    cap_smaller = earth_cap_area( rect.hi_lat )
    cap_larger = earth_cap_area( rect.lo_lat )
    ring_area = cap_larger - cap_smaller    
    long_frac = longitudinal_range( rect.west_long, rect.east_long ) / 360.    
    return ring_area * long_frac

# Return the annual emissions per square km within the given 'rc'
def emissions_per_square_km( rc : RegionCondition ) -> GHG:
    km_squared = area( rc.region )
    if km_squared == 0.:
        raise ValueError( "Region has zero area" )
    else:
        return rc.ghg_rate / km_squared

# Return the name of the 'RegionCondition' in 'rc' with the
# highest population density, or return None if there is 
# no 'RegionCondition' with a defined population density
def densest( rc : List[RegionCondition] ) -> Name:
    highest_density = 0.
    for x in rc:
        a = area( x.region )
        if a > 0.:
            density = x.pop / a
            if density > highest_density:
                highest_density = density
                densest_in_rc = x
    return densest_in_rc

# Return 'rc' projected into the future by 'y' years (>=0).
def project_condition( rc: RegionCondition, y : int ) -> RegionCondition:
    pop = rc.pop
    match rc.region.terrain: # "ocean", "mountains", "forest", or "other" 
        case "ocean":
            f = 1.01
        case "mountains":
            f = 1.05
        case "forest":
            f = 0.999
        case "other":
            f = 1.003
    fac = f ** y
    return RegionCondition(
        region = rc.region,
        year = rc.year + y,
        pop = rc.pop * fac,
        ghg_rate = rc.ghg_rate * fac )

# put all test cases in the "Tests" class.
class Tests(unittest.TestCase):
    delta = 1e-3
    
    def test_spherical_cap_area(self):
        r = 5.
        total_area = area_of_sphere( r )
        self.assertAlmostEqual( 
            spherical_cap_area( r, 0. ),
            0.,
            delta=self.delta )
        self.assertAlmostEqual( 
            spherical_cap_area( r, math.pi ),
            total_area,
            delta=self.delta )
        self.assertAlmostEqual( 
            spherical_cap_area( r, math.pi / 2. ),
            total_area  / 2.,
            delta=self.delta )
            
        area_45 = 2 * math.pi * ( r ** 2 ) * ( 1. - ( math.sqrt( 2. ) / 2. ) )
        self.assertAlmostEqual(
            spherical_cap_area( r, math.pi / 4. ),
            area_45,
            delta=self.delta )  
    def test_area(self):
        total_area = area_of_sphere( radius_earth )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 0., lo_lat = 0., east_long = 0., west_long = 0. ) ),
            0.,
            delta = self.delta )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 90, lo_lat = -90, east_long = 0, west_long = 0. ) ),
            total_area,
            delta = self.delta )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 90, lo_lat = 0, east_long = 0, west_long = 0. ) ),
            total_area / 2.,
            delta = self.delta )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 90, lo_lat = 0, east_long = 0, west_long = 0. ) ),
            total_area / 2.,
            delta = self.delta )

        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 90, lo_lat = 45, east_long = 0, west_long = 0. ) ),
            ( total_area / 2. ) * ( 1 - math.cos( math.pi / 4. ) ),
            delta = self.delta )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 45, lo_lat = 0, east_long = 0, west_long = 0. ) ),
            ( total_area / 2. ) * ( math.cos( math.pi / 4. ) ),
            delta = self.delta )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 45, lo_lat = -45, east_long = 0, west_long = 0. ) ),
            total_area * ( math.cos( math.pi / 4. ) ),
            delta = self.delta )

        # longitudinal detail
        pre_long = total_area * ( 0.5 + 0.5 * math.cos( math.pi / 4. ) )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 45, lo_lat = -90, west_long = 0., east_long = 0  ) ),
            pre_long,
            delta = self.delta )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 45, lo_lat = -90, west_long = 1e-6, east_long = 0 ) ),
            pre_long,
            delta = total_area * 1e-3 )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 45, lo_lat = -90, west_long = 0, east_long = 45 ) ),
            pre_long / 8.,
            delta = self.delta )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 45, lo_lat = -90, west_long = 0, east_long = 90 ) ),
            pre_long / 4.,
            delta = self.delta )
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 45, lo_lat = -90, west_long = 0, east_long = -90 ) ),
            pre_long * 0.75,
            delta = self.delta )

        # "...so a square area of width one degree and height one degree near the 
        # equator would be about 3600 square [nautical] miles"
        center_lat = 0.
        center_long = 0.
        deg_range = 1.
        rect = GlobeRect( 
            hi_lat = center_lat + deg_range * 0.5, 
            lo_lat = center_lat - deg_range * 0.5, 
            west_long = center_long - deg_range * 0.5, 
            east_long = center_long + deg_range * 0.5 )
        area_km = area( rect )
        area_miles = area_km * 0.386102
        area_nautical_miles = area_miles * 0.75512
        self.assertAlmostEqual(
            area_nautical_miles,
            3600.,
            delta = 10. )
        
    def test_emissions_per_square_km( self ):
        pass #todo

    def test_emissions_per_capita(self):
        pass #todo

    def test_project_condition(self):
        pass #todo

if (__name__ == '__main__'):
    unittest.main()
