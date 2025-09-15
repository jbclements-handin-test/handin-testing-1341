from typing import *
from dataclasses import dataclass
import unittest
import math
import sys

from globerect import *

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

    # Return the greenhouse gas emissions per person per year within 'rc'.
    def emissions_per_capita( self ) -> GHG:
        if self.pop == 0:
            raise ValueError( "Zero population in this region." )
        else:
            return self.ghg_rate / self.pop

    # Return the annual emissions per square km within the given 'rc'
    def emissions_per_square_km( self ) -> GHG:
        km_squared = self.region.rect.area()
        if km_squared == 0.:
            raise ValueError( "Region has zero area" )
        else:
            return self.ghg_rate / km_squared
