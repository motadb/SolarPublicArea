"""
Flask App - API e servidor principal
"""

import os
import json
from pathlib import Path
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
from backend.osm_fetcher import fetch_buildings, get_cities_list
from backend.geometry import (
    get_building_details, 
    sum_areas, 
    sum_perimeters,
    validate_feature
)

# Load environment variables
load_dotenv()

# Get absolute paths
BASE_DIR = Path(__file__).parent.parent
TEMPLATE_DIR = BASE_DIR / 'templates'
STATIC_DIR = BASE_DIR / 'static'

# Create Flask app with absolute paths
app = Flask(__name__, 
            template_folder=str(TEMPLATE_DIR), 
            static_folder=str(STATIC_DIR))

# Configuration
app.config['JSON_SORT_KEYS'] = False


# ============================================================================
# ROUTES - Frontend Pages
# ============================================================================

@app.route('/')
def index():
    """Tela inicial - seleção de cidade"""
    cities = get_cities_list()
    return render_template('index.html', cities=cities)


@app.route('/map')
def map_page():
    """Tela do mapa"""
    city = request.args.get('city', 'Viseu')
    return render_template('map.html', city=city)


# ============================================================================
# API ENDPOINTS - Data e Cálculos
# ============================================================================

@app.route('/api/cities', methods=['GET'])
def api_cities():
    """Retorna lista de cidades disponíveis"""
    cities = get_cities_list()
    return jsonify({
        "status": "ok",
        "cities": cities
    })


@app.route('/api/buildings', methods=['GET'])
def api_buildings():
    """
    Retorna GeoJSON com edifícios de uma cidade.
    
    Query params:
        - city: Nome da cidade (default: Viseu)
        - limit: Limitar número de features (default: None)
    """
    city = request.args.get('city', 'Viseu')
    limit = request.args.get('limit', type=int)
    
    print(f"📍 Buscando edifícios de {city}...")
    
    try:
        # Buscar edifícios via Overpass API
        geojson = fetch_buildings(city, use_cache=True)
        
        # Validar features
        features = geojson.get('features', [])
        print(f"   → Total de features brutos: {len(features)}")
        
        # Filtrar apenas features com geometry válida
        valid_features = []
        for feature in features:
            is_valid, msg = validate_feature(feature)
            if is_valid:
                valid_features.append(feature)
        
        print(f"   → Features válidas: {len(valid_features)}")
        
        # Aplicar limit se especificado
        if limit and limit > 0:
            valid_features = valid_features[:limit]
        
        # Retornar GeoJSON processado
        result = {
            "type": "FeatureCollection",
            "features": valid_features,
            "city": city,
            "total_features": len(valid_features)
        }
        
        return jsonify(result)
    
    except Exception as e:
        print(f"❌ Erro: {e}")
        return jsonify({
            "status": "error",
            "message": str(e),
            "features": []
        }), 500


@app.route('/api/building-detail/<building_id>', methods=['GET'])
def api_building_detail(building_id):
    """Retorna detalhes de um edifício específico"""
    city = request.args.get('city', 'Viseu')
    
    try:
        geojson = fetch_buildings(city, use_cache=True)
        features = geojson.get('features', [])
        
        # Encontrar o edifício
        for feature in features:
            if str(feature.get('id')) == building_id:
                details = get_building_details(feature)
                return jsonify({
                    "status": "ok",
                    "building": details
                })
        
        return jsonify({
            "status": "error",
            "message": f"Edifício {building_id} não encontrado"
        }), 404
    
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    """
    Calcula a soma de áreas para edifícios selecionados.
    
    Request body:
    {
        "city": "Viseu",
        "building_ids": ["123", "456", "789"]
    }
    """
    data = request.get_json()
    
    if not data:
        return jsonify({
            "status": "error",
            "message": "Nenhum dado enviado"
        }), 400
    
    city = data.get('city', 'Viseu')
    building_ids = data.get('building_ids', [])
    
    if not building_ids:
        return jsonify({
            "status": "error",
            "message": "Nenhum edifício selecionado"
        }), 400
    
    try:
        # Buscar edifícios
        geojson = fetch_buildings(city, use_cache=True)
        features = geojson.get('features', [])
        
        # Encontrar features selecionadas
        selected_features = []
        building_details_list = []
        
        for feature in features:
            if str(feature.get('id')) in [str(bid) for bid in building_ids]:
                selected_features.append(feature)
                details = get_building_details(feature)
                building_details_list.append(details)
        
        if not selected_features:
            return jsonify({
                "status": "error",
                "message": "Nenhum dos edifícios selecionados foi encontrado"
            }), 404
        
        # Calcular somas
        total_area = sum_areas(selected_features)
        total_perimeter = sum_perimeters(selected_features)
        
        return jsonify({
            "status": "ok",
            "city": city,
            "total_buildings": len(selected_features),
            "total_area_m2": total_area,
            "total_perimeter_m": total_perimeter,
            "buildings": building_details_list
        })
    
    except Exception as e:
        print(f"❌ Erro em /api/calculate: {e}")
        return jsonify({
            "status": "error",
            "message": str(e)
        }), 500


# ============================================================================
# Error Handlers
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"status": "error", "message": "Página não encontrada"}), 404


@app.errorhandler(500)
def server_error(error):
    return jsonify({"status": "error", "message": "Erro interno do servidor"}), 500


# ============================================================================
# Main
# ============================================================================

if __name__ == '__main__':
    # Debug mode
    debug_mode = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    print("""
    ┌─────────────────────────────────────────┐
    │  Solar Public Area - Calculator         │
    │  Flask App Starting...                  │
    └─────────────────────────────────────────┘
    """)
    
    print(f"🔗 http://localhost:5000")
    print(f"🐛 Debug Mode: {debug_mode}\n")
    
    app.run(debug=debug_mode, host='0.0.0.0', port=5000)
