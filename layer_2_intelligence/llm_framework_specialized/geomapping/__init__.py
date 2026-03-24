"""
Geomapping Module - Geographic Intelligence and Spatial Analysis

Provides comprehensive geospatial capabilities using FreeGeoDB datasets:
- Geocoding and reverse geocoding
- Spatial queries (nearby locations, boundaries, routes)
- Geographic intelligence for investigations
- WKT geometry support (POINT, MULTILINESTRING, MULTIPOLYGON)

Data Sources:
- Countries (252 polygons)
- Cities (102,511 locations)
- Airports (12,729 with ICAO/IATA codes)
- Regions (administrative boundaries)
- Roads and Railroads (transportation networks)
- Ports (maritime locations)
- Lakes (water bodies)
- Time Zones

Author: Veritaxis Development Team
License: Creative Commons Attribution 4.0 International (FreeGeoDB data)
"""

from .geodb import (
    # Main Classes
    GeoDatabase,
    GeoQuery,
    
    # Data Classes
    GeoLocation,
    GeoCountry,
    GeoCity,
    GeoAirport,
    GeoRegion,
    GeoPort,
    GeoRoute,
    GeoBoundary,
    
    # Enums
    LocationType,
    AirportCategory,
    RouteType,
    
    # Query Results
    GeocodeResult,
    ReverseGeocodeResult,
    NearbyResult,
    RouteAnalysis,
    BoundaryCheck,
    
    # Utilities
    WKTParser,
    DistanceCalculator,
    BoundingBox
)

__all__ = [
    # Main Classes
    'GeoDatabase',
    'GeoQuery',
    
    # Data Classes
    'GeoLocation',
    'GeoCountry',
    'GeoCity',
    'GeoAirport',
    'GeoRegion',
    'GeoPort',
    'GeoRoute',
    'GeoBoundary',
    
    # Enums
    'LocationType',
    'AirportCategory',
    'RouteType',
    
    # Query Results
    'GeocodeResult',
    'ReverseGeocodeResult',
    'NearbyResult',
    'RouteAnalysis',
    'BoundaryCheck',
    
    # Utilities
    'WKTParser',
    'DistanceCalculator',
    'BoundingBox'
]

__version__ = '1.0.0'
