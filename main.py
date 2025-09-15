from typing import *
from dataclasses import dataclass
import unittest
import math
import sys
sys.setrecursionlimit(10**6)

calpoly_email_addresses = ["gphilbri@calpoly.edu"]

Radians : TypeAlias = float
Degrees : TypeAlias = float

@dataclass(frozen=True)
class GlobeRect:
    # in [90,-90]
    lo_lat : Degrees
    hi_lat : Degrees
    # in [-180,180]
    west_long : Degrees
    east_long : Degrees
        
    def __post_init__( self ):
        if( self.lo_lat > self.hi_lat ):
            raise ValueError( "Misordered latitudes." )
    
    def lat_valid( lat ):
        return lat <= 90. and lat >= -90.
    def long_valid( long ):
        return long >= -180. and long <= 180.
    def valid( self ):
        lats_valid = lat_valid( lo_lat ) and lat_valid( hi_lat ) and lo_lat < hi_lat
        longs_valid = long_valid( west_long ) and long_valid( east_long )
        return lats_valid and longs_valid

# return the longitudinal width, in degrees, of a range that starts
# with 'west_long' in [-180,180] and continues eastward until reaching
# east_long in [-180,180]
def longitudinal_range( west_long : Degrees, east_long : Degrees ) -> Degrees:        
    if west_long == east_long or west_long == -1. * east_long:
        return 360        
    elif west_long > 0.:
        if east_long > west_long:
            return east_long - west_long
        else:
            return 360 - ( west_long - east_long )
    else:
        if east_long < west_long:
            return 360 - ( west_long - east_long )
        else:
            return east_long - west_long

# must be "ocean", "mountains", "forest", or "other" 
Terrain : TypeAlias = str

@dataclass(frozen=True)
class Region:
    rect : GlobeRect
    name : str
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

# in km
radius_earth = 6378 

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
    r = 6378    
    # find a ring area based on the difference between two spherical caps
    cap_smaller = earth_cap_area( rect.hi_lat )
    cap_larger = earth_cap_area( rect.lo_lat )
    ring_area = cap_larger - cap_smaller    
    long_frac = longitudinal_range( rect.west_long, rect.east_long ) / 360.    
    return ring_area * long_frac

# put all test cases in the "Tests" class.
class Tests(unittest.TestCase):
    delta = 1e-3
    
    def test_example_1(self):
        self.assertEqual(14,14)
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
        self.assertAlmostEqual(
            area( GlobeRect( hi_lat = 45, lo_lat = -90, east_long = 0, west_long = 0. ) ),
            ( total_area / 2. ) * ( math.cos( math.pi / 4. ) ),
            delta = self.delta )

        # WARXING
        # longitudinal detail
        #area_pre_long = ( total_area / 2. ) * ( math.cos( math.pi / 4. ) )
        #self.assertAlmostEqual(
        #    area( GlobeRect( hi_lat = 45, lo_lat = -90, east_long = 0, west_long = 1e6 ) ),
        #    area_pre_long,
        #    delta = self.delta )


    def test_longitudinal_range(self):
        self.assertEqual( longitudinal_range( 0, 0 ), 360 )            
        self.assertEqual( longitudinal_range( 0, -0 ), 360 )            
        self.assertEqual( longitudinal_range( 0, 45 ), 45 )            
        self.assertEqual( longitudinal_range( 0, 180 ), 180 )            
        self.assertEqual( longitudinal_range( 0, -180 ), 180 )            
        self.assertEqual( longitudinal_range( 0, -90 ), 270 )            
        self.assertEqual( longitudinal_range( 0, -1 ), 359 )            

        self.assertEqual( longitudinal_range( 90, 180 ), 90 )            
        self.assertEqual( longitudinal_range( 90, -180 ), 90 )            
        self.assertEqual( longitudinal_range( 90, -160 ), 110 )            
        self.assertEqual( longitudinal_range( 90, -45 ), 225 )            
        self.assertEqual( longitudinal_range( 90, 0 ), 270 )            
        self.assertEqual( longitudinal_range( 90, 45 ), 315 )            
        
        self.assertEqual( longitudinal_range( 180, -135 ), 45 )            
        self.assertEqual( longitudinal_range( 180, -45 ), 135 )            
        self.assertEqual( longitudinal_range( 180, 0 ), 180 )            
        self.assertEqual( longitudinal_range( 180, 45 ), 225 )            
        self.assertEqual( longitudinal_range( 180, -180 ), 360 )

        self.assertEqual( longitudinal_range( -180, -135 ), 45 )            
        self.assertEqual( longitudinal_range( -180, -45 ), 135 )            
        self.assertEqual( longitudinal_range( -180, 0 ), 180 )            
        self.assertEqual( longitudinal_range( -180, 45 ), 225 )            
        self.assertEqual( longitudinal_range( -180, -180 ), 360 )

        self.assertEqual( longitudinal_range( -90, -45 ), 45 )
        self.assertEqual( longitudinal_range( -90, 0 ), 90 )
        self.assertEqual( longitudinal_range( -90, 45 ), 135 )
        self.assertEqual( longitudinal_range( -90, 180 ), 270 )
        self.assertEqual( longitudinal_range( -90, -180 ), 270 )
        self.assertEqual( longitudinal_range( -90, -135 ), 315 )

        self.assertAlmostEqual( longitudinal_range( 1e6, 0 ), 360 - 1e6, 3 )        
        
    def test_emissions_per_capita(self):
        pass #warxing

if (__name__ == '__main__'):
    unittest.main()
