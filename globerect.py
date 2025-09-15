from typing import *
from dataclasses import dataclass
import unittest
import math
import sys

Radians : TypeAlias = float
Degrees : TypeAlias = float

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

# return the longitudinal width, in degrees, of a range that starts
# with 'west_long' in [-180,180] and continues eastward until reaching
# east_long in [-180,180]
def longitudinal_range( west_long : Degrees, east_long : Degrees ) -> Degrees:
    if west_long == east_long:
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

@dataclass(frozen=True)
class GlobeRect:
    # in [90,-90]
    lo_lat : Degrees
    # in [90,-90], >= 'lo_lat'
    hi_lat : Degrees
    # in [-180,180]
    west_long : Degrees
    # in [-180,180]
    east_long : Degrees

    @staticmethod            
    def lat_valid( lat ):
        return lat <= 90. and lat >= -90.
    @staticmethod            
    def long_valid( long ):
        return long >= -180. and long <= 180.

    def __post_init__( self ):
        if self.lo_lat > self.hi_lat:
            raise ValueError( "Misordered latitudes." )
        if not self.lat_valid( self.lo_lat ):
            raise ValueError( "Invalid lo_lat" )
        if not self.lat_valid( self.hi_lat ):
            raise ValueError( "Invalid hi_lat" )
        if not self.long_valid( self.west_long ):
            raise ValueError( "Invalid west_long" )
        if not self.long_valid( self.east_long ):
            raise ValueError( "Invalid east_long" )

    # Return the area of 'rect'
    def area( self ) -> KmSquared:
        r = radius_earth    
        # find a ring area based on the difference between two spherical caps
        cap_smaller = earth_cap_area( self.hi_lat )
        cap_larger = earth_cap_area( self.lo_lat )
        ring_area = cap_larger - cap_smaller    
        long_frac = longitudinal_range( self.west_long, self.east_long ) / 360.    
        return ring_area * long_frac

class GlobeRectTests(unittest.TestCase):
    delta = 1e-3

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
