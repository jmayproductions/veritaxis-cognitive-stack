"""
GeoDatabase Module - Geographic Intelligence System

Comprehensive geospatial analysis using FreeGeoDB datasets.
Supports geocoding, spatial queries, boundary detection, and route analysis.

FreeGeoDB Data License: Creative Commons Attribution 4.0 International
"""

import json
import math
import re
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any, Set
from collections import defaultdict


# ============================================================================
# ENUMERATIONS
# ============================================================================

class LocationType(Enum):
    """Types of geographic locations"""
    COUNTRY = "country"
    REGION = "region"
    CITY = "city"
    AIRPORT = "airport"
    PORT = "port"
    LAKE = "lake"
    ROAD = "road"
    RAILROAD = "railroad"
    TIMEZONE = "timezone"
    CUSTOM = "custom"


class AirportCategory(Enum):
    """Airport classification categories"""
    MAJOR = "major"
    MILITARY_MID = "military mid"
    REGIONAL = "regional"
    SMALL = "small"
    HELIPORT = "heliport"
    CLOSED = "closed"


class RouteType(Enum):
    """Transportation route types"""
    ROAD = "road"
    RAILROAD = "railroad"
    SHIPPING = "shipping"
    AIR = "air"


class GeometryType(Enum):
    """WKT geometry types"""
    POINT = "POINT"
    MULTIPOINT = "MULTIPOINT"
    LINESTRING = "LINESTRING"
    MULTILINESTRING = "MULTILINESTRING"
    POLYGON = "POLYGON"
    MULTIPOLYGON = "MULTIPOLYGON"


# ============================================================================
# DATA CLASSES
# ============================================================================

@dataclass
class GeoLocation:
    """Generic geographic location"""
    id: int
    location_type: LocationType
    name: str
    latitude: float
    longitude: float
    properties: Dict[str, Any] = field(default_factory=dict)
    geometry_wkt: Optional[str] = None
    
    def distance_to(self, other: 'GeoLocation') -> float:
        """Calculate distance to another location in kilometers"""
        return DistanceCalculator.haversine_distance(
            self.latitude, self.longitude,
            other.latitude, other.longitude
        )


@dataclass
class GeoCountry:
    """Country with boundary data"""
    id: int
    name: str
    formal_name: str
    sovereign: str
    iso_alpha2: str
    iso_alpha3: str
    iso_numeric3: int
    continent: str
    subregion: str
    geometry_wkt: str  # MULTIPOLYGON
    economy_level: Optional[str] = None
    income_level: Optional[str] = None
    
    def to_geolocation(self) -> GeoLocation:
        """Convert to generic GeoLocation"""
        # Calculate centroid from polygon
        lat, lon = WKTParser.get_centroid(self.geometry_wkt)
        return GeoLocation(
            id=self.id,
            location_type=LocationType.COUNTRY,
            name=self.name,
            latitude=lat,
            longitude=lon,
            properties={
                'formal_name': self.formal_name,
                'sovereign': self.sovereign,
                'iso_alpha2': self.iso_alpha2,
                'iso_alpha3': self.iso_alpha3,
                'continent': self.continent,
                'subregion': self.subregion
            },
            geometry_wkt=self.geometry_wkt
        )


@dataclass
class GeoCity:
    """City location"""
    id: int
    name: str
    name_ascii: str
    latitude: float
    longitude: float
    country: str
    country_iso_alpha3: str
    region: str
    time_zone: str
    is_capital: bool = False
    is_world_city: bool = False
    is_mega_city: bool = False
    name_alt: Optional[str] = None
    
    def to_geolocation(self) -> GeoLocation:
        """Convert to generic GeoLocation"""
        return GeoLocation(
            id=self.id,
            location_type=LocationType.CITY,
            name=self.name,
            latitude=self.latitude,
            longitude=self.longitude,
            properties={
                'name_ascii': self.name_ascii,
                'country': self.country,
                'country_iso': self.country_iso_alpha3,
                'region': self.region,
                'time_zone': self.time_zone,
                'is_capital': self.is_capital,
                'is_world_city': self.is_world_city,
                'is_mega_city': self.is_mega_city
            }
        )


@dataclass
class GeoAirport:
    """Airport location with codes"""
    id: int
    name_international: str
    name_local: str
    name_short: str
    latitude: float
    longitude: float
    continent: str
    country: str
    city: str
    icao: str  # International code (4 letters)
    iata: str  # Commercial code (3 letters)
    category: AirportCategory
    language: Optional[str] = None
    
    def to_geolocation(self) -> GeoLocation:
        """Convert to generic GeoLocation"""
        return GeoLocation(
            id=self.id,
            location_type=LocationType.AIRPORT,
            name=self.name_international,
            latitude=self.latitude,
            longitude=self.longitude,
            properties={
                'name_local': self.name_local,
                'name_short': self.name_short,
                'icao': self.icao,
                'iata': self.iata,
                'category': self.category.value,
                'country': self.country,
                'city': self.city
            }
        )


@dataclass
class GeoRegion:
    """Administrative region (state/province)"""
    id: int
    name: str
    country: str
    country_iso_alpha3: str
    geometry_wkt: str  # MULTIPOLYGON
    region_code: Optional[str] = None
    
    def to_geolocation(self) -> GeoLocation:
        """Convert to generic GeoLocation"""
        lat, lon = WKTParser.get_centroid(self.geometry_wkt)
        return GeoLocation(
            id=self.id,
            location_type=LocationType.REGION,
            name=self.name,
            latitude=lat,
            longitude=lon,
            properties={
                'country': self.country,
                'country_iso': self.country_iso_alpha3,
                'region_code': self.region_code
            },
            geometry_wkt=self.geometry_wkt
        )


@dataclass
class GeoPort:
    """Maritime port"""
    id: int
    name: str
    latitude: float
    longitude: float
    country: str
    country_iso_alpha3: str
    port_code: Optional[str] = None
    
    def to_geolocation(self) -> GeoLocation:
        """Convert to generic GeoLocation"""
        return GeoLocation(
            id=self.id,
            location_type=LocationType.PORT,
            name=self.name,
            latitude=self.latitude,
            longitude=self.longitude,
            properties={
                'country': self.country,
                'country_iso': self.country_iso_alpha3,
                'port_code': self.port_code
            }
        )


@dataclass
class GeoRoute:
    """Transportation route (road/railroad)"""
    id: int
    route_type: RouteType
    name: str
    geometry_wkt: str  # LINESTRING or MULTILINESTRING
    country: Optional[str] = None
    length_km: Optional[float] = None
    
    def get_waypoints(self) -> List[Tuple[float, float]]:
        """Extract waypoints from geometry"""
        return WKTParser.extract_coordinates(self.geometry_wkt)


@dataclass
class GeoBoundary:
    """Geographic boundary (country/region polygon)"""
    id: int
    name: str
    boundary_type: LocationType
    geometry_wkt: str  # POLYGON or MULTIPOLYGON
    properties: Dict[str, Any] = field(default_factory=dict)
    
    def contains_point(self, latitude: float, longitude: float) -> bool:
        """Check if point is within boundary"""
        return WKTParser.point_in_polygon(latitude, longitude, self.geometry_wkt)


# ============================================================================
# QUERY RESULTS
# ============================================================================

@dataclass
class GeocodeResult:
    """Geocoding result (address -> coordinates)"""
    query: str
    matches: List[GeoLocation]
    best_match: Optional[GeoLocation] = None
    confidence: float = 0.0  # 0-1 score
    
    def __bool__(self) -> bool:
        return len(self.matches) > 0


@dataclass
class ReverseGeocodeResult:
    """Reverse geocoding result (coordinates -> address)"""
    latitude: float
    longitude: float
    location: Optional[GeoLocation] = None
    city: Optional[GeoCity] = None
    region: Optional[GeoRegion] = None
    country: Optional[GeoCountry] = None
    distance_meters: float = 0.0
    formatted_address: str = ""
    
    def __bool__(self) -> bool:
        return self.location is not None


@dataclass
class NearbyResult:
    """Nearby locations search result"""
    center_latitude: float
    center_longitude: float
    radius_km: float
    location_type: Optional[LocationType]
    results: List[Tuple[GeoLocation, float]]  # (location, distance_km)
    total_found: int = 0
    
    def get_closest(self) -> Optional[Tuple[GeoLocation, float]]:
        """Get closest location"""
        return self.results[0] if self.results else None


@dataclass
class RouteAnalysis:
    """Route analysis result"""
    route: GeoRoute
    total_distance_km: float
    waypoints: List[Tuple[float, float]]
    countries_crossed: List[str]
    regions_crossed: List[str]
    nearest_airports: List[Tuple[GeoAirport, float]]  # (airport, distance_km)
    nearest_cities: List[Tuple[GeoCity, float]]


@dataclass
class BoundaryCheck:
    """Boundary containment check"""
    latitude: float
    longitude: float
    country: Optional[GeoCountry] = None
    region: Optional[GeoRegion] = None
    is_land: bool = False
    is_water: bool = False
    time_zone: Optional[str] = None


@dataclass
class BoundingBox:
    """Geographic bounding box"""
    min_latitude: float
    max_latitude: float
    min_longitude: float
    max_longitude: float
    
    def contains(self, latitude: float, longitude: float) -> bool:
        """Check if point is within bounding box"""
        return (self.min_latitude <= latitude <= self.max_latitude and
                self.min_longitude <= longitude <= self.max_longitude)
    
    def expand(self, distance_km: float):
        """Expand bounding box by distance in km"""
        # Rough approximation: 1 degree latitude ≈ 111 km
        lat_delta = distance_km / 111.0
        lon_delta = distance_km / (111.0 * math.cos(math.radians((self.min_latitude + self.max_latitude) / 2)))
        
        self.min_latitude -= lat_delta
        self.max_latitude += lat_delta
        self.min_longitude -= lon_delta
        self.max_longitude += lon_delta


# ============================================================================
# UTILITIES
# ============================================================================

class WKTParser:
    """Well-Known Text (WKT) geometry parser"""
    
    @staticmethod
    def extract_coordinates(wkt: str) -> List[Tuple[float, float]]:
        """Extract all coordinates from WKT string"""
        # Remove geometry type wrapper
        coords_str = re.sub(r'^[A-Z]+\s*\(+', '', wkt)
        coords_str = re.sub(r'\)+$', '', coords_str)
        
        # Extract number pairs
        coords = []
        for match in re.finditer(r'(-?\d+\.?\d*)\s+(-?\d+\.?\d*)', coords_str):
            lon, lat = float(match.group(1)), float(match.group(2))
            coords.append((lat, lon))
        
        return coords
    
    @staticmethod
    def get_centroid(wkt: str) -> Tuple[float, float]:
        """Calculate centroid of WKT geometry"""
        coords = WKTParser.extract_coordinates(wkt)
        if not coords:
            return (0.0, 0.0)
        
        lat_sum = sum(c[0] for c in coords)
        lon_sum = sum(c[1] for c in coords)
        count = len(coords)
        
        return (lat_sum / count, lon_sum / count)
    
    @staticmethod
    def get_bounding_box(wkt: str) -> BoundingBox:
        """Get bounding box of WKT geometry"""
        coords = WKTParser.extract_coordinates(wkt)
        if not coords:
            return BoundingBox(0, 0, 0, 0)
        
        lats = [c[0] for c in coords]
        lons = [c[1] for c in coords]
        
        return BoundingBox(
            min_latitude=min(lats),
            max_latitude=max(lats),
            min_longitude=min(lons),
            max_longitude=max(lons)
        )
    
    @staticmethod
    def point_in_polygon(latitude: float, longitude: float, wkt_polygon: str) -> bool:
        """Check if point is inside polygon using ray casting algorithm"""
        coords = WKTParser.extract_coordinates(wkt_polygon)
        if not coords:
            return False
        
        # Ray casting algorithm
        inside = False
        j = len(coords) - 1
        
        for i in range(len(coords)):
            lat_i, lon_i = coords[i]
            lat_j, lon_j = coords[j]
            
            if ((lon_i > longitude) != (lon_j > longitude)) and \
               (latitude < (lat_j - lat_i) * (longitude - lon_i) / (lon_j - lon_i) + lat_i):
                inside = not inside
            
            j = i
        
        return inside
    
    @staticmethod
    def get_geometry_type(wkt: str) -> Optional[GeometryType]:
        """Determine WKT geometry type"""
        for geo_type in GeometryType:
            if wkt.strip().upper().startswith(geo_type.value):
                return geo_type
        return None


class DistanceCalculator:
    """Geographic distance calculations"""
    
    EARTH_RADIUS_KM = 6371.0
    
    @staticmethod
    def haversine_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate great-circle distance between two points using Haversine formula
        Returns distance in kilometers
        """
        # Convert to radians
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Haversine formula
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return DistanceCalculator.EARTH_RADIUS_KM * c
    
    @staticmethod
    def bearing(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Calculate initial bearing from point 1 to point 2
        Returns bearing in degrees (0-360)
        """
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlon = math.radians(lon2 - lon1)
        
        x = math.sin(dlon) * math.cos(lat2_rad)
        y = math.cos(lat1_rad) * math.sin(lat2_rad) - \
            math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(dlon)
        
        bearing = math.atan2(x, y)
        bearing_deg = math.degrees(bearing)
        
        return (bearing_deg + 360) % 360


# ============================================================================
# MAIN DATABASE CLASS
# ============================================================================

class GeoDatabase:
    """
    Main geographic database interface
    Loads and manages FreeGeoDB datasets
    """
    
    DEPENDENCIES_AVAILABLE = True
    
    def __init__(self, data_dir: Optional[str] = None):
        """
        Initialize geographic database
        
        Args:
            data_dir: Path to FreeGeoDB JSON files directory
                     Default: downloads/FreeGeoDB-extracted/FreeGeoDB-master/Source/json
        """
        if data_dir is None:
            # Default to FreeGeoDB location
            base_dir = Path(__file__).parent.parent.parent.parent.parent
            data_dir = base_dir / "downloads" / "FreeGeoDB-extracted" / "FreeGeoDB-master" / "Source" / "json"
        
        self.data_dir = Path(data_dir)
        
        # Datasets (lazy loaded)
        self._countries: Optional[List[GeoCountry]] = None
        self._cities: Optional[List[GeoCity]] = None
        self._airports: Optional[List[GeoAirport]] = None
        self._regions: Optional[List[GeoRegion]] = None
        self._ports: Optional[List[GeoPort]] = None
        self._roads: Optional[List[GeoRoute]] = None
        self._railroads: Optional[List[GeoRoute]] = None
        
        # Indexes for fast lookups
        self._country_index: Dict[str, GeoCountry] = {}
        self._airport_icao_index: Dict[str, GeoAirport] = {}
        self._airport_iata_index: Dict[str, GeoAirport] = {}
        self._city_index: Dict[str, List[GeoCity]] = {}
    
    # ========================================================================
    # DATA LOADING
    # ========================================================================
    
    def load_countries(self) -> List[GeoCountry]:
        """Load countries dataset"""
        if self._countries is not None:
            return self._countries
        
        countries_file = self.data_dir / "countries.json"
        if not countries_file.exists():
            raise FileNotFoundError(f"Countries dataset not found: {countries_file}")
        
        with open(countries_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self._countries = []
        for item in data:
            country = GeoCountry(
                id=item['id'],
                name=item['name'],
                formal_name=item.get('formal', item['name']),
                sovereign=item.get('sovereign', item['name']),
                iso_alpha2=item['iso_alpha2'],
                iso_alpha3=item['iso_alpha3'],
                iso_numeric3=item['iso_numeric3'],
                continent=item['continent'],
                subregion=item['subregion'],
                geometry_wkt=item['coordinates_wkt'],
                economy_level=item.get('economy_level'),
                income_level=item.get('income_level')
            )
            self._countries.append(country)
            
            # Build index
            self._country_index[str(country.iso_alpha2).upper()] = country
            self._country_index[str(country.iso_alpha3).upper()] = country
            self._country_index[country.name.upper()] = country
        
        return self._countries
    
    def load_cities(self) -> List[GeoCity]:
        """Load cities dataset"""
        if self._cities is not None:
            return self._cities
        
        cities_file = self.data_dir / "cities.json"
        if not cities_file.exists():
            raise FileNotFoundError(f"Cities dataset not found: {cities_file}")
        
        with open(cities_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self._cities = []
        for item in data:
            # Extract coordinates from WKT
            coords = WKTParser.extract_coordinates(item['coordinates_wkt'])
            if not coords:
                continue
            lat, lon = coords[0]
            
            city = GeoCity(
                id=item['id'],
                name=item['name'],
                name_ascii=item['name_ascii'],
                latitude=lat,
                longitude=lon,
                country=item['country'],
                country_iso_alpha3=item['country_iso_alpha3'],
                region=item['region'],
                time_zone=item['time_zone'],
                is_capital=bool(item.get('is_capital', 0)),
                is_world_city=bool(item.get('is_world_city', 0)),
                is_mega_city=bool(item.get('is_mega_city', 0)),
                name_alt=item.get('name_alt')
            )
            self._cities.append(city)
            
            # Build index
            key = city.name.upper()
            if key not in self._city_index:
                self._city_index[key] = []
            self._city_index[key].append(city)
        
        return self._cities
    
    def load_airports(self) -> List[GeoAirport]:
        """Load airports dataset"""
        if self._airports is not None:
            return self._airports
        
        airports_file = self.data_dir / "airports.json"
        if not airports_file.exists():
            raise FileNotFoundError(f"Airports dataset not found: {airports_file}")
        
        with open(airports_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self._airports = []
        for item in data:
            # Extract coordinates from WKT
            coords = WKTParser.extract_coordinates(item['coordinates_wkt'])
            if not coords:
                continue
            lat, lon = coords[0]
            
            try:
                category = AirportCategory(item['category'])
            except ValueError:
                category = AirportCategory.REGIONAL
            
            airport = GeoAirport(
                id=item['id'],
                name_international=item['name_international'],
                name_local=item['name_local'],
                name_short=item['name_short'],
                latitude=lat,
                longitude=lon,
                continent=item['continent'],
                country=item['country'],
                city=item['city'],
                icao=item['icao'],
                iata=item['iata'],
                category=category,
                language=item.get('language')
            )
            self._airports.append(airport)
            
            # Build indexes
            self._airport_icao_index[airport.icao.upper()] = airport
            self._airport_iata_index[airport.iata.upper()] = airport
        
        return self._airports
    
    def load_ports(self) -> List[GeoPort]:
        """Load ports dataset"""
        if self._ports is not None:
            return self._ports
        
        ports_file = self.data_dir / "ports.json"
        if not ports_file.exists():
            raise FileNotFoundError(f"Ports dataset not found: {ports_file}")
        
        with open(ports_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self._ports = []
        for item in data:
            # Extract coordinates from WKT
            coords = WKTParser.extract_coordinates(item['coordinates_wkt'])
            if not coords:
                continue
            lat, lon = coords[0]
            
            port = GeoPort(
                id=item['id'],
                name=item['name'],
                latitude=lat,
                longitude=lon,
                country=item.get('country', 'Unknown'),
                country_iso_alpha3=item.get('country_iso_alpha3', 'UNK'),
                port_code=item.get('port_code')
            )
            self._ports.append(port)
        
        return self._ports
    
    # ========================================================================
    # GEOCODING
    # ========================================================================
    
    def geocode(self, query: str, limit: int = 10) -> GeocodeResult:
        """
        Convert address/place name to coordinates
        
        Args:
            query: Address or place name to geocode
            limit: Maximum number of results
        
        Returns:
            GeocodeResult with matching locations
        """
        query_upper = query.upper()
        matches = []
        
        # Ensure datasets are loaded
        self.load_cities()
        self.load_airports()
        self.load_countries()
        
        # Search cities
        if query_upper in self._city_index:
            for city in self._city_index[query_upper][:limit]:
                matches.append(city.to_geolocation())
        
        # Search airports by code
        if query_upper in self._airport_icao_index:
            matches.append(self._airport_icao_index[query_upper].to_geolocation())
        if query_upper in self._airport_iata_index:
            matches.append(self._airport_iata_index[query_upper].to_geolocation())
        
        # Search countries
        if query_upper in self._country_index:
            matches.append(self._country_index[query_upper].to_geolocation())
        
        # Fuzzy search if no exact matches
        if not matches:
            for city_name, cities in self._city_index.items():
                if query_upper in city_name:
                    for city in cities[:2]:
                        matches.append(city.to_geolocation())
                        if len(matches) >= limit:
                            break
                if len(matches) >= limit:
                    break
        
        # Calculate confidence
        confidence = 1.0 if matches and matches[0].name.upper() == query_upper else 0.5
        
        return GeocodeResult(
            query=query,
            matches=matches[:limit],
            best_match=matches[0] if matches else None,
            confidence=confidence
        )
    
    def reverse_geocode(self, latitude: float, longitude: float, max_distance_km: float = 100) -> ReverseGeocodeResult:
        """
        Convert coordinates to address/location
        
        Args:
            latitude: Latitude in degrees
            longitude: Longitude in degrees
            max_distance_km: Maximum search radius
        
        Returns:
            ReverseGeocodeResult with closest location
        """
        # Find closest city
        closest_city = None
        closest_distance = float('inf')
        
        self.load_cities()
        for city in self._cities:
            distance = DistanceCalculator.haversine_distance(
                latitude, longitude, city.latitude, city.longitude
            )
            if distance < closest_distance and distance <= max_distance_km:
                closest_distance = distance
                closest_city = city
        
        # Find country (check boundaries)
        country = self._find_country_for_point(latitude, longitude)
        
        # Build formatted address
        parts = []
        if closest_city:
            parts.append(closest_city.name)
            parts.append(closest_city.region)
        if country:
            parts.append(country.name)
        
        formatted_address = ", ".join(parts) if parts else f"{latitude:.4f}, {longitude:.4f}"
        
        return ReverseGeocodeResult(
            latitude=latitude,
            longitude=longitude,
            location=closest_city.to_geolocation() if closest_city else None,
            city=closest_city,
            country=country,
            distance_meters=closest_distance * 1000 if closest_city else 0,
            formatted_address=formatted_address
        )
    
    def _find_country_for_point(self, latitude: float, longitude: float) -> Optional[GeoCountry]:
        """Find country containing point"""
        self.load_countries()
        
        for country in self._countries:
            # Quick bounding box check first
            bbox = WKTParser.get_bounding_box(country.geometry_wkt)
            if not bbox.contains(latitude, longitude):
                continue
            
            # Precise polygon check
            if WKTParser.point_in_polygon(latitude, longitude, country.geometry_wkt):
                return country
        
        return None
    
    # ========================================================================
    # SPATIAL QUERIES
    # ========================================================================
    
    def find_nearby(
        self,
        latitude: float,
        longitude: float,
        radius_km: float = 50,
        location_type: Optional[LocationType] = None,
        limit: int = 20
    ) -> NearbyResult:
        """
        Find locations near coordinates
        
        Args:
            latitude: Center latitude
            longitude: Center longitude
            radius_km: Search radius in kilometers
            location_type: Filter by location type (None = all types)
            limit: Maximum results
        
        Returns:
            NearbyResult with matching locations
        """
        results = []
        
        # Search cities
        if location_type is None or location_type == LocationType.CITY:
            self.load_cities()
            for city in self._cities:
                distance = DistanceCalculator.haversine_distance(
                    latitude, longitude, city.latitude, city.longitude
                )
                if distance <= radius_km:
                    results.append((city.to_geolocation(), distance))
        
        # Search airports
        if location_type is None or location_type == LocationType.AIRPORT:
            self.load_airports()
            for airport in self._airports:
                distance = DistanceCalculator.haversine_distance(
                    latitude, longitude, airport.latitude, airport.longitude
                )
                if distance <= radius_km:
                    results.append((airport.to_geolocation(), distance))
        
        # Search ports
        if location_type is None or location_type == LocationType.PORT:
            self.load_ports()
            for port in self._ports:
                distance = DistanceCalculator.haversine_distance(
                    latitude, longitude, port.latitude, port.longitude
                )
                if distance <= radius_km:
                    results.append((port.to_geolocation(), distance))
        
        # Sort by distance
        results.sort(key=lambda x: x[1])
        
        return NearbyResult(
            center_latitude=latitude,
            center_longitude=longitude,
            radius_km=radius_km,
            location_type=location_type,
            results=results[:limit],
            total_found=len(results)
        )
    
    def check_boundary(self, latitude: float, longitude: float) -> BoundaryCheck:
        """
        Check what country/region contains point
        
        Args:
            latitude: Latitude to check
            longitude: Longitude to check
        
        Returns:
            BoundaryCheck with containment information
        """
        country = self._find_country_for_point(latitude, longitude)
        
        # Find closest city to determine timezone
        reverse_result = self.reverse_geocode(latitude, longitude, max_distance_km=500)
        
        return BoundaryCheck(
            latitude=latitude,
            longitude=longitude,
            country=country,
            is_land=country is not None,
            is_water=country is None,
            time_zone=reverse_result.city.time_zone if reverse_result.city else None
        )
    
    def get_airport_by_code(self, code: str) -> Optional[GeoAirport]:
        """Get airport by ICAO or IATA code"""
        self.load_airports()
        code_upper = code.upper()
        
        if len(code) == 4:  # ICAO
            return self._airport_icao_index.get(code_upper)
        elif len(code) == 3:  # IATA
            return self._airport_iata_index.get(code_upper)
        
        return None
    
    def get_country(self, iso_code: str) -> Optional[GeoCountry]:
        """Get country by ISO code (2 or 3 letter) or name"""
        self.load_countries()
        return self._country_index.get(iso_code.upper())


# ============================================================================
# QUERY INTERFACE
# ============================================================================

class GeoQuery:
    """High-level query interface for geographic data"""
    
    def __init__(self, database: Optional[GeoDatabase] = None):
        """
        Initialize query interface
        
        Args:
            database: GeoDatabase instance (creates new if None)
        """
        self.db = database if database else GeoDatabase()
    
    def where_is(self, query: str) -> Optional[GeoLocation]:
        """Simple geocoding query"""
        result = self.db.geocode(query, limit=1)
        return result.best_match
    
    def what_is_at(self, latitude: float, longitude: float) -> str:
        """Simple reverse geocoding query"""
        result = self.db.reverse_geocode(latitude, longitude)
        return result.formatted_address
    
    def nearest_airport(self, latitude: float, longitude: float) -> Optional[Tuple[GeoAirport, float]]:
        """Find nearest airport to coordinates"""
        result = self.db.find_nearby(
            latitude, longitude,
            radius_km=500,
            location_type=LocationType.AIRPORT,
            limit=1
        )
        
        if result.results:
            loc, dist = result.results[0]
            airport = self.db.get_airport_by_code(loc.properties.get('icao', ''))
            return (airport, dist) if airport else None
        
        return None
    
    def cities_near(self, latitude: float, longitude: float, radius_km: float = 100) -> List[Tuple[GeoCity, float]]:
        """Find cities near coordinates"""
        result = self.db.find_nearby(
            latitude, longitude,
            radius_km=radius_km,
            location_type=LocationType.CITY,
            limit=50
        )
        
        cities = []
        for loc, dist in result.results:
            city_matches = self.db._city_index.get(loc.name.upper(), [])
            if city_matches:
                cities.append((city_matches[0], dist))
        
        return cities


# ============================================================================
# DEMO FUNCTION
# ============================================================================

def demo_geomapping():
    """Demonstrate geomapping capabilities"""
    print("=== GeoMapping Demo ===\n")
    
    try:
        # Initialize
        db = GeoDatabase()
        query = GeoQuery(db)
        
        # Geocoding
        print("1. Geocoding: 'New York'")
        result = db.geocode("New York")
        if result:
            loc = result.best_match
            print(f"   Found: {loc.name} at ({loc.latitude:.4f}, {loc.longitude:.4f})")
            print(f"   Country: {loc.properties.get('country')}")
        
        # Reverse geocoding
        print("\n2. Reverse Geocoding: (40.7128, -74.0060)")
        rev_result = db.reverse_geocode(40.7128, -74.0060)
        print(f"   Address: {rev_result.formatted_address}")
        
        # Airport lookup
        print("\n3. Airport Lookup: JFK")
        airport = db.get_airport_by_code("JFK")
        if airport:
            print(f"   {airport.name_international}")
            print(f"   ICAO: {airport.icao}, IATA: {airport.iata}")
            print(f"   Location: {airport.city}, {airport.country}")
        
        # Nearby search
        print("\n4. Nearby Airports (50km radius from NYC)")
        nearby = db.find_nearby(40.7128, -74.0060, radius_km=50, location_type=LocationType.AIRPORT)
        for loc, dist in nearby.results[:3]:
            print(f"   {loc.name}: {dist:.1f} km")
        
        # Boundary check
        print("\n5. Boundary Check: (51.5074, -0.1278) [London]")
        boundary = db.check_boundary(51.5074, -0.1278)
        if boundary.country:
            print(f"   Country: {boundary.country.name}")
            print(f"   Time Zone: {boundary.time_zone}")
        
        print("\n✅ Demo complete!")
        
    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print("Please ensure FreeGeoDB data is extracted to:")
        print("downloads/FreeGeoDB-extracted/FreeGeoDB-master/Source/json/")
    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    demo_geomapping()
