from typing import *
from dataclasses import dataclass
import unittest
import math
import sys

from globerect import *
from regioncondition import *
sys.setrecursionlimit(10**6)

calpoly_email_addresses = ["gphilbri@calpoly.edu"]
        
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
        
# Return the name of the 'RegionCondition' in 'rc' with the highest
# population density, or None if 'rc' contains no regions with nonzero area.
def densest( rc : List[ RegionCondition ] ) -> Union[ Name, None ]:
    highest_density = 0.
    densest_in_rc = None
    for x in rc:
        a = x.region.rect.area()
        if a > 0.:
            density = x.pop / a
            if density >= highest_density:
                highest_density = density
                densest_in_rc = x
    if densest_in_rc is None:
        return densest_in_rc
    else:
        return densest_in_rc.region.name

# Return the multiplier to apply to a 'RegionCondition''s 
# population and emissions with each year into the future
# based on 'terrain'.
def growth_rate( terrain : Terrain ) -> float:
    match terrain:
        case "ocean":
            return 1.01
        case "mountains":
            return 1.05
        case "forest":
            return 0.999
        case "other":
            return 1.003
        case _:
            raise ValueError( "Illegal terrain value" )

# Return 'rc' projected into the future by 'y' years (>=0).
def project_condition( rc: RegionCondition, y : int ) -> RegionCondition:
    pop = rc.pop
    f = growth_rate( rc.region.terrain )
    fac = f ** y
    return RegionCondition(
        region = rc.region,
        year = rc.year + y,
        pop = round( rc.pop * fac ),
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

        def area( rect : GlobeRect ) -> KmSquared:
            return rect.area()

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
        rect = GlobeRect( lo_lat = 0, hi_lat = 0, west_long = 0, east_long = 0 )
        rc = RegionCondition(
            region = Region(
                    rect = rect,
                    name = "Dummy",
                    terrain = "other" ),
            year = 2025,
            pop = 0,
            ghg_rate = 1000 )
        self.assertRaises( ValueError, RegionCondition.emissions_per_square_km, rc )

        rect = GlobeRect( lo_lat = 0, hi_lat = 45, west_long = 0, east_long = 45 )
        area = rect.area()
        rc = RegionCondition(
            region = Region(
                    rect = rect,
                    name = "Dummy",
                    terrain = "other" ),
            year = 2025,
            pop = 0,
            ghg_rate = 1000 )
        self.assertAlmostEqual( rc.emissions_per_square_km(), 1000. / area, delta = self.delta )

        rect = GlobeRect( lo_lat = 0, hi_lat = 45, west_long = 0, east_long = 45 )
        area = rect.area()
        rc = RegionCondition(
            region = Region(
                    rect = rect,
                    name = "Dummy",
                    terrain = "other" ),
            year = 2025,
            pop = 0,
            ghg_rate = 0 )
        self.assertEqual( rc.emissions_per_square_km(), 0 )

    def test_emissions_per_capita(self):
        rect = GlobeRect( lo_lat = 0, hi_lat = 0, west_long = 0, east_long = 0 )

        rc = RegionCondition(
            region = Region(
                    rect = rect,
                    name = "Dummy",
                    terrain = "other" ),
            year = 2025,
            pop = 0,
            ghg_rate = 0 )
        self.assertRaises( ValueError, RegionCondition.emissions_per_capita, rc )
        rc = RegionCondition(
            region = Region(
                    rect = rect,
                    name = "Dummy",
                    terrain = "other" ),
            year = 2025,
            pop = 100,
            ghg_rate = 0. )
        self.assertEqual( rc.emissions_per_capita(), 0 )
        rc = RegionCondition(
            region = Region(
                    rect = rect,
                    name = "Dummy",
                    terrain = "other" ),
            year = 2025,
            pop = 100,
            ghg_rate = 1000. )
        self.assertAlmostEqual( rc.emissions_per_capita(), 10., delta=self.delta )

    def test_densest(self):
        self.assertEqual( densest([]), None )

        rc_list = \
            [
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 0, west_long = 0, east_long = 0 ),
                            name = "Dummy",
                            terrain = "other" ),
                    year = 2025,
                    pop = 100,
                    ghg_rate = 1000. )
            ]
        self.assertEqual( densest( rc_list ), None )

        rc_list = \
            [
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 45, west_long = 0, east_long = 45 ),
                            name = "zero people",
                            terrain = "other" ),
                    year = 2025,
                    pop = 0,
                    ghg_rate = 1000. ),
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 0, west_long = 0, east_long = 0 ),
                            name = "zero area",
                            terrain = "other" ),
                    year = 2025,
                    pop = 100,
                    ghg_rate = 1000. )
            ]
        self.assertEqual( densest( rc_list ), "zero people" )

        rc_list = \
            [
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 45, west_long = 0, east_long = 45 ),
                            name = "zero people",
                            terrain = "other" ),
                    year = 2025,
                    pop = 0,
                    ghg_rate = 1000. ),
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 45, west_long = 0, east_long = 45 ),
                            name = "some people",
                            terrain = "other" ),
                    year = 2025,
                    pop = 100,
                    ghg_rate = 1000. ),
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 0, west_long = 0, east_long = 0 ),
                            name = "zero area",
                            terrain = "other" ),
                    year = 2025,
                    pop = 100,
                    ghg_rate = 1000. )
            ]
        self.assertEqual( densest( rc_list ), "some people" )

        rc_list = \
            [
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 45, west_long = 0, east_long = 45 ),
                            name = "zero people",
                            terrain = "other" ),
                    year = 2025,
                    pop = 0,
                    ghg_rate = 1000. ),
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 45, west_long = 0, east_long = 45 ),
                            name = "some people",
                            terrain = "other" ),
                    year = 2025,
                    pop = 100,
                    ghg_rate = 1000. ),
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 45, west_long = 0, east_long = 45 ),
                            name = "most people",
                            terrain = "other" ),
                    year = 2025,
                    pop = 100000,
                    ghg_rate = 1000. ),
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 45, west_long = 0, east_long = 45 ),
                            name = "more people",
                            terrain = "other" ),
                    year = 2025,
                    pop = 5000,
                    ghg_rate = 1000. ),
                RegionCondition(
                    region = Region(
                            rect = GlobeRect( lo_lat = 0, hi_lat = 0, west_long = 0, east_long = 0 ),
                            name = "zero area",
                            terrain = "other" ),
                    year = 2025,
                    pop = 100,
                    ghg_rate = 1000. )
            ]
        self.assertEqual( densest( rc_list ), "most people" )

    def test_project_condition(self):
        rect = GlobeRect( lo_lat = 0, hi_lat = 0, west_long = 0, east_long = 0 )
        terrains = [ "ocean", "mountains", "forest", "other" ]
        years = [ 0, 1, 10, 1000 ]
        initial_year = 2025

        for terrain in terrains:
            annual_f = growth_rate( terrain )

            for year in years:
                total_f = annual_f ** year

                # zero population
                rc_a = RegionCondition(
                    region = Region(
                            rect = rect,
                            name = "",
                            terrain = terrain ),
                    year = initial_year,
                    pop = 0,
                    ghg_rate = 1000. )
                rc_b = project_condition( rc_a, year )
                self.assertEqual( rc_b.pop, 0 )
                self.assertAlmostEqual( rc_b.ghg_rate, 1000. * total_f )

                # zero ghg
                rc_a = RegionCondition(
                    region = Region(
                            rect = rect,
                            name = "",
                            terrain = terrain ),
                    year = initial_year,
                    pop = 1000,
                    ghg_rate = 0. )
                rc_b = project_condition( rc_a, year )
                self.assertEqual( rc_b.pop, round( 1000 * total_f ) )
                self.assertAlmostEqual( rc_b.ghg_rate, 0. )

                # generic case
                rc_a = RegionCondition(
                    region = Region(
                            rect = rect,
                            name = "",
                            terrain = terrain ),
                    year = initial_year,
                    pop = 500,
                    ghg_rate = 300. )
                rc_b = project_condition( rc_a, year )
                self.assertEqual( rc_b.pop, round( 500 * total_f ) )
                self.assertAlmostEqual( rc_b.ghg_rate, 300 * total_f )

if (__name__ == '__main__'):
    unittest.main()
