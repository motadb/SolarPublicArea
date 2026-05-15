"""
Geometry Module - Cálculos de área, perímetro e processamento de polígonos
"""

from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.ops import unary_union
from typing import Dict, List, Tuple, Optional
import math


def get_polygon_from_feature(feature: Dict) -> Optional[Polygon | MultiPolygon]:
    """
    Extrai polígono de uma feature GeoJSON.
    
    Args:
        feature: Feature GeoJSON
    
    Returns:
        Shapely Polygon ou MultiPolygon, ou None se inválido
    """
    try:
        if 'geometry' not in feature:
            return None
        
        geom = feature['geometry']
        if geom is None:
            return None
        
        return shape(geom)
    except Exception as e:
        print(f"⚠️ Erro ao processar polígono: {e}")
        return None


def calculate_area(feature: Dict) -> float:
    """
    Calcula a área de um edifício em m².
    
    Args:
        feature: Feature GeoJSON com geometry
    
    Returns:
        Área em m²
    """
    poly = get_polygon_from_feature(feature)
    
    if poly is None or poly.is_empty:
        return 0.0
    
    # Converteremos de graus para metros
    # Para uma latitude aprox 40.64 (Viseu)
    # 1 grau de latitude ≈ 111,000 metros
    # 1 grau de longitude ≈ 111,000 * cos(latitude) metros
    
    lat = 40.64  # Latitude de Viseu em radianos (aproximado)
    lat_rad = math.radians(lat)
    
    # Scaling factors
    meters_per_degree_lat = 111000  # ~111 km por grau de latitude
    meters_per_degree_lon = 111000 * math.cos(lat_rad)  # Varia com latitude
    
    # Calcular área em graus²
    area_degrees_sq = poly.area
    
    # Converteremos para m²
    # Aproximação: área em m² = área em graus² * (111000)² * cos(lat)
    area_m2 = area_degrees_sq * meters_per_degree_lat * meters_per_degree_lon
    
    return max(0, area_m2)  # Garantir que não é negativa


def calculate_perimeter(feature: Dict) -> float:
    """
    Calcula o perímetro de um edifício em metros.
    
    Args:
        feature: Feature GeoJSON com geometry
    
    Returns:
        Perímetro em metros
    """
    poly = get_polygon_from_feature(feature)
    
    if poly is None or poly.is_empty:
        return 0.0
    
    # Scaling factors (mesmo que em calculate_area)
    lat = 40.64
    lat_rad = math.radians(lat)
    
    meters_per_degree_lat = 111000
    meters_per_degree_lon = 111000 * math.cos(lat_rad)
    
    # Perímetro em graus
    perimeter_degrees = poly.length
    
    # Aproximação para m (usando média dos dois scaling factors)
    avg_meters_per_degree = (meters_per_degree_lat + meters_per_degree_lon) / 2
    perimeter_m = perimeter_degrees * avg_meters_per_degree
    
    return max(0, perimeter_m)


def get_building_details(feature: Dict) -> Dict:
    """
    Retorna detalhes completos de um edifício.
    
    Args:
        feature: Feature GeoJSON
    
    Returns:
        Dict com id, área, perímetro, coordenadas do centróide
    """
    poly = get_polygon_from_feature(feature)
    
    area = calculate_area(feature)
    perimeter = calculate_perimeter(feature)
    
    # Centróide (para coordenadas representativas)
    centroid = None
    if poly and not poly.is_empty:
        centroid = poly.centroid
        centroid = {"lat": centroid.y, "lng": centroid.x}
    
    # Properties do OSM
    props = feature.get('properties', {})
    
    return {
        "id": feature.get('id', 'unknown'),
        "name": props.get('name', props.get('building:type', 'Edifício')),
        "area_m2": round(area, 2),
        "perimeter_m": round(perimeter, 2),
        "centroid": centroid,
        "tags": props,
    }


def sum_areas(features: List[Dict]) -> float:
    """
    Calcula a soma de áreas de múltiplos edifícios.
    
    Args:
        features: Lista de features GeoJSON
    
    Returns:
        Soma total de áreas em m²
    """
    total = sum(calculate_area(f) for f in features)
    return round(total, 2)


def sum_perimeters(features: List[Dict]) -> float:
    """
    Calcula a soma de perímetros de múltiplos edifícios.
    
    Args:
        features: Lista de features GeoJSON
    
    Returns:
        Soma total de perímetros em metros
    """
    total = sum(calculate_perimeter(f) for f in features)
    return round(total, 2)


def validate_feature(feature: Dict) -> Tuple[bool, str]:
    """
    Valida uma feature para garantir que tem geometry válida.
    
    Returns:
        Tupla (é_válida, mensagem)
    """
    if 'geometry' not in feature:
        return False, "Sem geometry"
    
    if feature['geometry'] is None:
        return False, "Geometry é None"
    
    poly = get_polygon_from_feature(feature)
    if poly is None:
        return False, "Não consegui converter para polígono"
    
    if poly.is_empty:
        return False, "Polígono vazio"
    
    if not poly.is_valid:
        return False, "Polígono inválido"
    
    area = calculate_area(feature)
    if area < 1:  # Menos de 1 m²
        return False, f"Área muito pequena ({area} m²)"
    
    return True, "OK"


if __name__ == "__main__":
    # Teste com um polígono simples
    from shapely.geometry import Polygon
    
    # Square de 100m x 100m = 10,000 m²
    # Em coordenadas (aproximadas):
    simple_feature = {
        "geometry": {
            "type": "Polygon",
            "coordinates": [[
                [-7.27, 40.64],
                [-7.269, 40.64],
                [-7.269, 40.641],
                [-7.27, 40.641],
                [-7.27, 40.64]
            ]]
        }
    }
    
    area = calculate_area(simple_feature)
    perim = calculate_perimeter(simple_feature)
    
    print(f"Teste - Quadrado ~100m x ~100m")
    print(f"Área: {area:.2f} m²")
    print(f"Perímetro: {perim:.2f} m")
