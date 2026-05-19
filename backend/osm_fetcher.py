"""
OSM Fetcher - Busca dados de edifícios do OpenStreetMap via Overpass API
"""

import json
import os
from pathlib import Path
import overpass
import requests
from typing import Dict, List, Optional

# Cache directory
CACHE_DIR = Path(__file__).parent.parent / "data"
CACHE_DIR.mkdir(exist_ok=True)

DEMO_DIR = CACHE_DIR / "demo"
DEMO_DIR.mkdir(exist_ok=True)


def get_cache_file(city: str) -> Path:
    """Get cache file path for a city"""
    return CACHE_DIR / f"{city.lower()}_buildings.json"


def get_demo_file(city: str) -> Path:
    """Get demo data file path for a city"""
    return DEMO_DIR / f"{city.lower()}_buildings.json"


def _extract_lon_lat_points(geojson: Dict) -> List[List[float]]:
    """Extrai pontos [lon, lat] de geometrias Polygon simples."""
    points: List[List[float]] = []
    for feature in geojson.get('features', []):
        geometry = feature.get('geometry', {})
        if geometry.get('type') != 'Polygon':
            continue
        for ring in geometry.get('coordinates', []):
            for point in ring:
                if isinstance(point, list) and len(point) >= 2:
                    points.append(point)
    return points


def _is_cache_inside_bbox(geojson: Dict, bbox: str) -> bool:
    """Valida se o centro do cache está dentro da bbox esperada."""
    try:
        lat_min, lon_min, lat_max, lon_max = [float(v) for v in bbox.split(',')]
    except Exception:
        return True

    points = _extract_lon_lat_points(geojson)
    if not points:
        return True

    lons = [p[0] for p in points]
    lats = [p[1] for p in points]
    center_lat = (min(lats) + max(lats)) / 2
    center_lon = (min(lons) + max(lons)) / 2

    # Margem pequena para tolerância numérica
    margin = 0.01
    return (
        (lat_min - margin) <= center_lat <= (lat_max + margin)
        and (lon_min - margin) <= center_lon <= (lon_max + margin)
    )


def osm_to_geojson(osm_data: Dict) -> Dict:
    """
    Converte dados do Overpass API (formato OSM JSON) para GeoJSON.
    
    Args:
        osm_data: Resposta JSON do Overpass API
    
    Returns:
        GeoJSON FeatureCollection
    """
    features = []
    elements = osm_data.get('elements', [])
    
    # Index de nós para coordenadas (necessário para reconstruir ways/relations)
    nodes_index = {}
    for elem in elements:
        if elem.get('type') == 'node':
            node_id = elem.get('id')
            nodes_index[node_id] = {
                'lat': elem.get('lat'),
                'lon': elem.get('lon')
            }
    
    # Processar ways e relations
    feature_id = 0
    for elem in elements:
        elem_type = elem.get('type')
        
        if elem_type == 'way':
            coords = []
            
            # Se a geometria já está disponível (quando usar `out geom`)
            if 'geometry' in elem:
                for point in elem.get('geometry', []):
                    coords.append([point.get('lon'), point.get('lat')])
            else:
                # Reconstruir coordenadas do way a partir dos node_ids
                for node_id in elem.get('nodes', []):
                    if node_id in nodes_index:
                        node = nodes_index[node_id]
                        coords.append([node['lon'], node['lat']])
            
            if len(coords) >= 3:
                # Criar feature Polygon
                feature = {
                    'type': 'Feature',
                    'id': feature_id,
                    'geometry': {
                        'type': 'Polygon',
                        'coordinates': [coords]
                    },
                    'properties': elem.get('tags', {})
                }
                features.append(feature)
                feature_id += 1
        
        elif elem_type == 'relation':
            # Para relations, usar a geometria já calculada pelo Overpass
            if 'geometry' in elem:
                geom = elem.get('geometry', [])
                
                # Converter geometry para coordenadas
                coords = []
                for point in geom:
                    coords.append([point.get('lon'), point.get('lat')])
                
                if len(coords) >= 3:
                    feature = {
                        'type': 'Feature',
                        'id': feature_id,
                        'geometry': {
                            'type': 'Polygon',
                            'coordinates': [coords]
                        },
                        'properties': elem.get('tags', {})
                    }
                    features.append(feature)
                    feature_id += 1
    
    return {
        'type': 'FeatureCollection',
        'features': features
    }


def fetch_buildings(city: str = "Viseu", use_cache: bool = True) -> Dict:
    """
    Busca edifícios públicos de uma cidade via Overpass API.
    
    Args:
        city: Nome da cidade (ex: "Viseu", "Porto", "Lisboa")
        use_cache: Se True, usa cache local se disponível
    
    Returns:
        GeoJSON com polígonos de edifícios
    
    Example:
        >>> data = fetch_buildings("Viseu")
        >>> print(len(data['features']))  # Número de edifícios
    """
    
    # Bounding boxes para cada cidade (formato: lat_min,lon_min,lat_max,lon_max)
    # Coordenadas adquiridas de OpenStreetMap
    city_bounds = {
        'Viseu': '40.63,-7.95,40.70,-7.86',
        'Porto': '41.12,-8.72,41.19,-8.57',
        'Lisboa': '38.69,-9.25,38.77,-9.09',
        'Covilhã': '40.25,-7.55,40.32,-7.42',
        'Guarda': '40.50,-7.35,40.57,-7.20',
        'Celorico da Beira': '40.43,-7.55,40.48,-7.42',
        'Aveiro': '40.61,-8.70,40.67,-8.58',
        'Braga': '41.53,-8.48,41.58,-8.39',
        'Coimbra': '40.27,-8.55,40.32,-8.40',
        'Faro': '36.98,-8.00,37.05,-7.87'
    }
    
    # Obter bounding box para a cidade (ou usar Viseu como fallback)
    bbox = city_bounds.get(city, city_bounds['Viseu'])
    
    cache_file = get_cache_file(city)
    cached_data: Optional[Dict] = None
    
    # Tentar carregar do cache
    if use_cache and cache_file.exists():
        print(f"📦 Carregando edifícios de {city} do cache...")
        with open(cache_file, 'r', encoding='utf-8') as f:
            cached_data = json.load(f)

        if _is_cache_inside_bbox(cached_data, bbox):
            return cached_data

        print(f"⚠️ Cache de {city} fora da bbox esperada. A refazer download...")
    
    print(f"🌐 Buscando edifícios de {city} no OpenStreetMap...")
    print(f"   Bounding box: {bbox}")
    
    # Query Overpass API para todos os edifícios
    query = f"""
    [out:json];
    (
      way["building"]({bbox});
      relation["building"]({bbox});
    );
    out body geom;
    """
    
    overpass_endpoints = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
        "https://overpass.openstreetmap.ru/api/interpreter",
    ]

    for url in overpass_endpoints:
        try:
            print(f"🌐 Overpass endpoint: {url}")
            headers = {
                'Accept': 'application/json',
                'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8',
                'User-Agent': 'SolarPublicArea/1.0 (Building Analysis Tool)'
            }

            response = requests.post(url, data=query, timeout=180, headers=headers)

            # Verificar status da resposta
            if response.status_code != 200:
                print(f"❌ Overpass API erro {response.status_code}: {response.text[:200]}")
                response.raise_for_status()

            data = response.json()

            # Converter OSM JSON para GeoJSON
            geojson = osm_to_geojson(data)

            if geojson and 'features' in geojson and len(geojson['features']) > 0:
                print(f"✅ Encontrados {len(geojson['features'])} edifícios")

                # Guardar em cache
                with open(cache_file, 'w', encoding='utf-8') as f:
                    json.dump(geojson, f, ensure_ascii=False)

                return geojson

        except Exception as e:
            print(f"⚠️ Overpass indisponível em {url}: {type(e).__name__}: {e}")

    # Se o refresh falhar, usar cache antigo como fallback
    if cached_data is not None:
        print(f"⚠️ A usar cache antigo de {city} como fallback")
        return cached_data
    
    # Se Overpass falhar, tentar carregar dados de teste/demo
    print(f"📂 Tentando carregar dados de demonstração...")
    demo_file = get_demo_file(city)
    
    if demo_file.exists():
        try:
            # Tentar ambos os encodings (utf-8-sig para ficheiros com BOM, utf-8 normal)
            try:
                with open(demo_file, 'r', encoding='utf-8-sig') as f:
                    geojson = json.load(f)
            except:
                with open(demo_file, 'r', encoding='utf-8') as f:
                    geojson = json.load(f)
                    
            print(f"✅ Carregados {len(geojson.get('features', []))} edifícios de demonstração")
            return geojson
        except Exception as e:
            print(f"❌ Erro ao carregar dados de demonstração: {e}")
    
    print(f"⚠️ Nenhum edifício encontrado para {city}")
    return {"type": "FeatureCollection", "features": []}


def get_cities_list() -> List[str]:
    """Retorna lista de cidades disponíveis"""
    return ["Viseu", "Porto", "Lisboa", "Covilhã"]


def clear_cache(city: str = None) -> None:
    """
    Limpa o cache local.
    
    Args:
        city: Se None, limpa todo o cache. Senão, limpa apenas da cidade especificada
    """
    if city:
        cache_file = get_cache_file(city)
        if cache_file.exists():
            cache_file.unlink()
            print(f"✓ Cache de {city} limpo")
    else:
        # Limpar tudo
        for f in CACHE_DIR.glob("*_buildings.json"):
            f.unlink()
        print("✓ Todo o cache foi limpo")


if __name__ == "__main__":
    # Teste rápido
    data = fetch_buildings("Viseu", use_cache=False)
    print(f"\nGeoJSON com {len(data['features'])} features")
    if data['features']:
        print(f"Primeiro edifício: {data['features'][0]}")
