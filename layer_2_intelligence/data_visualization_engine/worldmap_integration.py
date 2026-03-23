"""
Worldmap Integration Module
Integrates Grafana Worldmap Panel functionality into Veritaxis Visualization Suite

Based on: grafana/worldmap-panel
Provides geospatial mapping with overlays, circles, and data visualization
Supports geohash decoding, tile servers, and interactive maps

Module 182: Worldmap Geospatial Visualization
"""

import json
import math
from typing import Dict, List, Tuple, Optional, Any, Union
from dataclasses import dataclass, field
from enum import Enum
import base64


class TileServer(Enum):
    """Available tile servers for base maps"""
    CARTODB_POSITRON = "cartodb_positron"
    CARTODB_DARK = "cartodb_dark"
    OPENSTREETMAP = "openstreetmap"
    STAMEN_TERRAIN = "stamen_terrain"
    STAMEN_TONER = "stamen_toner"
    ESRI_WORLDIMAGERY = "esri_worldimagery"


class LocationDataFormat(Enum):
    """Data format for location information"""
    TIME_SERIES = "time_series"  # Metric name matches location key
    TABLE = "table"              # Tabular with geohash or lat/lon columns
    GEOJSON = "geojson"          # GeoJSON format
    JSON_ENDPOINT = "json_endpoint"  # JSON from HTTP endpoint


class CircleScaling(Enum):
    """Circle size scaling methods"""
    LINEAR = "linear"
    SQRT = "sqrt"
    LOG = "log"
    FIXED = "fixed"


@dataclass
class TileServerConfig:
    """Configuration for tile server"""
    name: str
    url: str
    attribution: str
    subdomains: str = "abc"
    max_zoom: int = 18
    detect_retina: bool = True
    reuse_tiles: bool = True


@dataclass
class MapCenter:
    """Map center coordinates"""
    latitude: float
    longitude: float
    zoom: int = 1
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'lat': self.latitude,
            'lon': self.longitude,
            'zoom': self.zoom
        }


@dataclass
class LocationData:
    """Location data point"""
    key: str
    latitude: float
    longitude: float
    name: str
    value: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'key': self.key,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'name': self.name,
            'value': self.value,
            'metadata': self.metadata
        }


@dataclass
class DataPoint:
    """Data point for visualization"""
    key: str
    value: float
    locationName: str
    latitude: float
    longitude: float
    timestamp: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'key': self.key,
            'value': self.value,
            'locationName': self.locationName,
            'latitude': self.latitude,
            'longitude': self.longitude,
            'timestamp': self.timestamp
        }


@dataclass
class CircleMarker:
    """Circle marker configuration"""
    location: str
    latitude: float
    longitude: float
    value: float
    radius: float
    color: str
    opacity: float = 0.7
    fillOpacity: float = 0.5
    weight: int = 2
    popup: Optional[str] = None
    tooltip: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'location': self.location,
            'lat': self.latitude,
            'lon': self.longitude,
            'value': self.value,
            'radius': self.radius,
            'color': self.color,
            'opacity': self.opacity,
            'fillOpacity': self.fillOpacity,
            'weight': self.weight,
            'popup': self.popup,
            'tooltip': self.tooltip
        }


@dataclass
class LegendConfig:
    """Legend configuration"""
    position: str = "bottomleft"
    thresholds: List[float] = field(default_factory=list)
    colors: List[str] = field(default_factory=list)
    show: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'position': self.position,
            'thresholds': self.thresholds,
            'colors': self.colors,
            'show': self.show
        }


@dataclass
class WorldmapConfig:
    """Worldmap panel configuration"""
    map_center: MapCenter
    tile_server: TileServer = TileServer.CARTODB_POSITRON
    initial_zoom: int = 1
    circle_min_size: int = 2
    circle_max_size: int = 30
    circle_scaling: CircleScaling = CircleScaling.LINEAR
    hide_empty: bool = True
    hide_zero: bool = False
    show_legend: bool = True
    legend: Optional[LegendConfig] = None
    colors: List[str] = field(default_factory=lambda: ['#299c46', '#e0b400', '#e24d42'])
    thresholds: List[float] = field(default_factory=lambda: [0, 50, 100])
    mouse_wheel_zoom: bool = True
    sticky_labels: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'mapCenter': self.map_center.to_dict(),
            'tileServer': self.tile_server.value,
            'initialZoom': self.initial_zoom,
            'circleMinSize': self.circle_min_size,
            'circleMaxSize': self.circle_max_size,
            'circleScaling': self.circle_scaling.value,
            'hideEmpty': self.hide_empty,
            'hideZero': self.hide_zero,
            'showLegend': self.show_legend,
            'legend': self.legend.to_dict() if self.legend else None,
            'colors': self.colors,
            'thresholds': self.thresholds,
            'mouseWheelZoom': self.mouse_wheel_zoom,
            'stickyLabels': self.sticky_labels
        }


class GeohashDecoder:
    """Geohash decoder for converting geohashes to lat/lon coordinates"""
    
    BASE32 = '0123456789bcdefghjkmnpqrstuvwxyz'
    BITS = [16, 8, 4, 2, 1]
    
    @classmethod
    def decode(cls, geohash: str) -> Tuple[float, float]:
        """
        Decode a geohash string to latitude and longitude
        
        Args:
            geohash: Geohash string to decode
            
        Returns:
            Tuple of (latitude, longitude)
        """
        if not geohash or len(geohash) == 0:
            raise ValueError("Missing geohash value")
        
        is_even = True
        lat = [-90.0, 90.0]
        lon = [-180.0, 180.0]
        
        for char in geohash:
            base32_decoded = cls.BASE32.index(char)
            
            for mask in cls.BITS:
                if is_even:
                    cls._refine_interval(lon, base32_decoded, mask)
                else:
                    cls._refine_interval(lat, base32_decoded, mask)
                is_even = not is_even
        
        lat_center = (lat[0] + lat[1]) / 2
        lon_center = (lon[0] + lon[1]) / 2
        
        return (lat_center, lon_center)
    
    @staticmethod
    def _refine_interval(interval: List[float], base32_decoded: int, mask: int):
        """Refine the interval based on mask"""
        if base32_decoded & mask:
            interval[0] = (interval[0] + interval[1]) / 2
        else:
            interval[1] = (interval[0] + interval[1]) / 2
    
    @classmethod
    def encode(cls, latitude: float, longitude: float, precision: int = 12) -> str:
        """
        Encode latitude and longitude to geohash
        
        Args:
            latitude: Latitude value
            longitude: Longitude value
            precision: Geohash precision (default 12)
            
        Returns:
            Geohash string
        """
        lat = [-90.0, 90.0]
        lon = [-180.0, 180.0]
        geohash = []
        is_even = True
        bit = 0
        ch = 0
        
        while len(geohash) < precision:
            if is_even:
                mid = (lon[0] + lon[1]) / 2
                if longitude > mid:
                    ch |= cls.BITS[bit]
                    lon[0] = mid
                else:
                    lon[1] = mid
            else:
                mid = (lat[0] + lat[1]) / 2
                if latitude > mid:
                    ch |= cls.BITS[bit]
                    lat[0] = mid
                else:
                    lat[1] = mid
            
            is_even = not is_even
            
            if bit < 4:
                bit += 1
            else:
                geohash.append(cls.BASE32[ch])
                bit = 0
                ch = 0
        
        return ''.join(geohash)


class WorldmapPanel:
    """
    Worldmap panel for geospatial data visualization
    Integrates Grafana worldmap-panel functionality
    """
    
    # Default tile server configurations
    TILE_SERVERS = {
        TileServer.CARTODB_POSITRON: TileServerConfig(
            name="CartoDB Positron",
            url="https://cartodb-basemaps-{s}.global.ssl.fastly.net/light_all/{z}/{x}/{y}.png",
            attribution='&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a> '
                       '&copy; <a href="http://cartodb.com/attributions">CartoDB</a>',
            subdomains="abcd"
        ),
        TileServer.CARTODB_DARK: TileServerConfig(
            name="CartoDB Dark",
            url="https://cartodb-basemaps-{s}.global.ssl.fastly.net/dark_all/{z}/{x}/{y}.png",
            attribution='&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a> '
                       '&copy; <a href="http://cartodb.com/attributions">CartoDB</a>',
            subdomains="abcd"
        ),
        TileServer.OPENSTREETMAP: TileServerConfig(
            name="OpenStreetMap",
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",
            attribution='&copy; <a href="http://www.openstreetmap.org/copyright">OpenStreetMap</a>',
            subdomains="abc"
        ),
        TileServer.STAMEN_TERRAIN: TileServerConfig(
            name="Stamen Terrain",
            url="https://stamen-tiles-{s}.a.ssl.fastly.net/terrain/{z}/{x}/{y}.png",
            attribution='Map tiles by <a href="http://stamen.com">Stamen Design</a>',
            subdomains="abcd"
        ),
        TileServer.STAMEN_TONER: TileServerConfig(
            name="Stamen Toner",
            url="https://stamen-tiles-{s}.a.ssl.fastly.net/toner/{z}/{x}/{y}.png",
            attribution='Map tiles by <a href="http://stamen.com">Stamen Design</a>',
            subdomains="abcd"
        ),
        TileServer.ESRI_WORLDIMAGERY: TileServerConfig(
            name="ESRI World Imagery",
            url="https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            attribution='Tiles &copy; Esri',
            subdomains=""
        )
    }
    
    def __init__(self, config: WorldmapConfig):
        """
        Initialize worldmap panel
        
        Args:
            config: Worldmap configuration
        """
        self.config = config
        self.data_points: List[DataPoint] = []
        self.locations: Dict[str, LocationData] = {}
        self.circles: List[CircleMarker] = []
        
    def set_locations(self, locations: List[LocationData]):
        """
        Set location data for mapping
        
        Args:
            locations: List of location data points
        """
        self.locations = {loc.key: loc for loc in locations}
        
    def load_locations_from_json(self, json_data: Union[str, List[Dict]]) -> int:
        """
        Load locations from JSON data
        
        Args:
            json_data: JSON string or list of location dictionaries
            
        Returns:
            Number of locations loaded
        """
        if isinstance(json_data, str):
            data = json.loads(json_data)
        else:
            data = json_data
        
        locations = []
        for item in data:
            loc = LocationData(
                key=item['key'],
                latitude=item['latitude'],
                longitude=item['longitude'],
                name=item['name'],
                value=item.get('value'),
                metadata=item.get('metadata', {})
            )
            locations.append(loc)
        
        self.set_locations(locations)
        return len(locations)
    
    def add_data_point(self, key: str, value: float, timestamp: Optional[int] = None):
        """
        Add a data point for visualization
        
        Args:
            key: Location key matching location data
            value: Data value
            timestamp: Optional timestamp
        """
        if key not in self.locations:
            raise ValueError(f"Location key '{key}' not found in location data")
        
        loc = self.locations[key]
        dp = DataPoint(
            key=key,
            value=value,
            locationName=loc.name,
            latitude=loc.latitude,
            longitude=loc.longitude,
            timestamp=timestamp
        )
        self.data_points.append(dp)
    
    def add_data_points(self, data: List[Dict[str, Any]]):
        """
        Add multiple data points
        
        Args:
            data: List of data point dictionaries with 'key' and 'value'
        """
        for item in data:
            self.add_data_point(item['key'], item['value'], item.get('timestamp'))
    
    def add_geohash_data(self, geohash: str, value: float, name: Optional[str] = None):
        """
        Add data point using geohash
        
        Args:
            geohash: Geohash string
            value: Data value
            name: Optional location name
        """
        lat, lon = GeohashDecoder.decode(geohash)
        
        dp = DataPoint(
            key=geohash,
            value=value,
            locationName=name or f"Location {geohash[:6]}",
            latitude=lat,
            longitude=lon
        )
        self.data_points.append(dp)
    
    def _calculate_circle_radius(self, value: float, min_val: float, max_val: float) -> float:
        """
        Calculate circle radius based on value and scaling method
        
        Args:
            value: Data value
            min_val: Minimum value in dataset
            max_val: Maximum value in dataset
            
        Returns:
            Circle radius in pixels
        """
        if max_val == min_val:
            return self.config.circle_min_size
        
        normalized = (value - min_val) / (max_val - min_val)
        
        if self.config.circle_scaling == CircleScaling.LINEAR:
            scaled = normalized
        elif self.config.circle_scaling == CircleScaling.SQRT:
            scaled = math.sqrt(normalized)
        elif self.config.circle_scaling == CircleScaling.LOG:
            scaled = math.log10(1 + normalized * 9) / math.log10(10)
        else:  # FIXED
            return self.config.circle_max_size
        
        radius = self.config.circle_min_size + scaled * (
            self.config.circle_max_size - self.config.circle_min_size
        )
        return radius
    
    def _get_color_for_value(self, value: float) -> str:
        """
        Get color for value based on thresholds
        
        Args:
            value: Data value
            
        Returns:
            Color hex code
        """
        thresholds = self.config.thresholds
        colors = self.config.colors
        
        for i, threshold in enumerate(thresholds):
            if value < threshold:
                return colors[i] if i < len(colors) else colors[-1]
        
        return colors[-1] if colors else '#299c46'
    
    def _filter_data_points(self) -> List[DataPoint]:
        """
        Filter data points based on configuration
        
        Returns:
            Filtered list of data points
        """
        filtered = []
        for dp in self.data_points:
            if self.config.hide_empty and dp.value is None:
                continue
            if self.config.hide_zero and dp.value == 0:
                continue
            filtered.append(dp)
        return filtered
    
    def generate_circles(self) -> List[CircleMarker]:
        """
        Generate circle markers for data points
        
        Returns:
            List of circle markers
        """
        filtered_data = self._filter_data_points()
        
        if not filtered_data:
            self.circles = []
            return []
        
        values = [dp.value for dp in filtered_data if dp.value is not None]
        min_val = min(values) if values else 0
        max_val = max(values) if values else 1
        
        circles = []
        for dp in filtered_data:
            if dp.value is None:
                continue
            
            radius = self._calculate_circle_radius(dp.value, min_val, max_val)
            color = self._get_color_for_value(dp.value)
            
            popup = f"{dp.locationName}<br>Value: {dp.value:.2f}"
            tooltip = f"{dp.locationName}: {dp.value:.2f}"
            
            circle = CircleMarker(
                location=dp.key,
                latitude=dp.latitude,
                longitude=dp.longitude,
                value=dp.value,
                radius=radius,
                color=color,
                popup=popup,
                tooltip=tooltip
            )
            circles.append(circle)
        
        self.circles = circles
        return circles
    
    def render_to_dict(self) -> Dict[str, Any]:
        """
        Render worldmap to dictionary for JSON export
        
        Returns:
            Dictionary representation
        """
        circles = self.generate_circles()
        
        return {
            'type': 'worldmap-panel',
            'config': self.config.to_dict(),
            'tileServer': self.TILE_SERVERS[self.config.tile_server].__dict__,
            'circles': [c.to_dict() for c in circles],
            'dataPoints': [dp.to_dict() for dp in self.data_points],
            'locations': {k: v.to_dict() for k, v in self.locations.items()}
        }
    
    def export_to_json(self, filepath: str):
        """
        Export worldmap to JSON file
        
        Args:
            filepath: Output file path
        """
        data = self.render_to_dict()
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
    
    def export_to_geojson(self) -> Dict[str, Any]:
        """
        Export circles as GeoJSON
        
        Returns:
            GeoJSON FeatureCollection
        """
        features = []
        for circle in self.circles:
            feature = {
                'type': 'Feature',
                'geometry': {
                    'type': 'Point',
                    'coordinates': [circle.longitude, circle.latitude]
                },
                'properties': {
                    'location': circle.location,
                    'value': circle.value,
                    'radius': circle.radius,
                    'color': circle.color,
                    'popup': circle.popup,
                    'tooltip': circle.tooltip
                }
            }
            features.append(feature)
        
        return {
            'type': 'FeatureCollection',
            'features': features
        }
    
    @staticmethod
    def load_country_locations() -> List[LocationData]:
        """
        Load default country location data
        
        Returns:
            List of country locations
        """
        # Sample country data - in production this would load from external JSON
        countries = [
            {"key": "US", "latitude": 37.09024, "longitude": -95.712891, "name": "United States"},
            {"key": "CA", "latitude": 56.130366, "longitude": -106.346771, "name": "Canada"},
            {"key": "GB", "latitude": 55.378051, "longitude": -3.435973, "name": "United Kingdom"},
            {"key": "DE", "latitude": 51.165691, "longitude": 10.451526, "name": "Germany"},
            {"key": "FR", "latitude": 46.227638, "longitude": 2.213749, "name": "France"},
            {"key": "IT", "latitude": 41.871940, "longitude": 12.567380, "name": "Italy"},
            {"key": "ES", "latitude": 40.463667, "longitude": -3.74922, "name": "Spain"},
            {"key": "JP", "latitude": 36.204824, "longitude": 138.252924, "name": "Japan"},
            {"key": "CN", "latitude": 35.86166, "longitude": 104.195397, "name": "China"},
            {"key": "IN", "latitude": 20.593684, "longitude": 78.96288, "name": "India"},
            {"key": "BR", "latitude": -14.235004, "longitude": -51.92528, "name": "Brazil"},
            {"key": "AU", "latitude": -25.274398, "longitude": 133.775136, "name": "Australia"},
            {"key": "RU", "latitude": 61.52401, "longitude": 105.318756, "name": "Russia"},
            {"key": "MX", "latitude": 23.634501, "longitude": -102.552784, "name": "Mexico"},
            {"key": "ZA", "latitude": -30.559482, "longitude": 22.937506, "name": "South Africa"},
            {"key": "SE", "latitude": 60.128161, "longitude": 18.643501, "name": "Sweden"},
            {"key": "NO", "latitude": 60.472024, "longitude": 8.468946, "name": "Norway"},
            {"key": "FI", "latitude": 61.92411, "longitude": 25.748151, "name": "Finland"},
            {"key": "DK", "latitude": 56.26392, "longitude": 9.501785, "name": "Denmark"},
            {"key": "NL", "latitude": 52.132633, "longitude": 5.291266, "name": "Netherlands"},
        ]
        
        return [LocationData(**c) for c in countries]


# Example usage and helper functions
def create_world_traffic_map(
    data: List[Dict[str, Any]],
    center: Tuple[float, float] = (20.0, 0.0),
    zoom: int = 2
) -> WorldmapPanel:
    """
    Create a worldmap for traffic/metric visualization
    
    Args:
        data: List of dicts with 'country_code' and 'value'
        center: Map center (lat, lon)
        zoom: Initial zoom level
        
    Returns:
        Configured WorldmapPanel
    """
    config = WorldmapConfig(
        map_center=MapCenter(latitude=center[0], longitude=center[1], zoom=zoom),
        tile_server=TileServer.CARTODB_POSITRON,
        colors=['#73BF69', '#FADE2A', '#F2495C'],
        thresholds=[1000, 10000, 100000],
        circle_scaling=CircleScaling.SQRT
    )
    
    panel = WorldmapPanel(config)
    panel.set_locations(WorldmapPanel.load_country_locations())
    
    for item in data:
        panel.add_data_point(item['country_code'], item['value'])
    
    return panel


def create_geohash_heatmap(
    geohash_data: List[Dict[str, Any]],
    center: Tuple[float, float] = (37.0, -95.0),
    zoom: int = 4
) -> WorldmapPanel:
    """
    Create a worldmap from geohash data
    
    Args:
        geohash_data: List of dicts with 'geohash' and 'value'
        center: Map center (lat, lon)
        zoom: Initial zoom level
        
    Returns:
        Configured WorldmapPanel
    """
    config = WorldmapConfig(
        map_center=MapCenter(latitude=center[0], longitude=center[1], zoom=zoom),
        tile_server=TileServer.CARTODB_DARK,
        colors=['#37872D', '#E0B400', '#C4162A'],
        thresholds=[10, 50, 100],
        circle_scaling=CircleScaling.LINEAR,
        hide_zero=True
    )
    
    panel = WorldmapPanel(config)
    
    for item in geohash_data:
        panel.add_geohash_data(
            item['geohash'],
            item['value'],
            item.get('name')
        )
    
    return panel


__all__ = [
    'WorldmapPanel',
    'GeohashDecoder',
    'WorldmapConfig',
    'MapCenter',
    'LocationData',
    'DataPoint',
    'CircleMarker',
    'LegendConfig',
    'TileServer',
    'TileServerConfig',
    'LocationDataFormat',
    'CircleScaling',
    'create_world_traffic_map',
    'create_geohash_heatmap'
]
