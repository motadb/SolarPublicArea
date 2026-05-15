"""
Test Geometry Module
"""

import pytest
from backend.geometry import (
    calculate_area,
    calculate_perimeter,
    sum_areas,
    get_building_details,
    validate_feature
)


class TestGeometryCalculations:
    """Testes para cálculos geométricos"""
    
    @pytest.fixture
    def simple_square_feature(self):
        """Feature com um quadrado simples"""
        return {
            "id": 1,
            "type": "Feature",
            "geometry": {
                "type": "Polygon",
                "coordinates": [[
                    [-7.27, 40.64],
                    [-7.269, 40.64],
                    [-7.269, 40.641],
                    [-7.27, 40.641],
                    [-7.27, 40.64]
                ]]
            },
            "properties": {
                "name": "Test Square",
                "building": "yes"
            }
        }
    
    @pytest.fixture
    def invalid_feature(self):
        """Feature inválida (sem geometry)"""
        return {
            "id": 2,
            "type": "Feature",
            "geometry": None,
            "properties": {"name": "Invalid"}
        }
    
    def test_calculate_area_valid(self, simple_square_feature):
        """Deve calcular área para feature válida"""
        area = calculate_area(simple_square_feature)
        assert area > 0, "Área deve ser positiva"
        assert isinstance(area, float), "Área deve ser float"
        # Aproximadamente 1200m² (111km por grau)
        assert area > 1000, "Quadrado deve ter área > 1000 m²"
    
    def test_calculate_area_invalid(self, invalid_feature):
        """Deve retornar 0 para feature inválida"""
        area = calculate_area(invalid_feature)
        assert area == 0, "Feature inválida deve retornar área 0"
    
    def test_calculate_perimeter_valid(self, simple_square_feature):
        """Deve calcular perímetro para feature válida"""
        perimeter = calculate_perimeter(simple_square_feature)
        assert perimeter > 0, "Perímetro deve ser positivo"
        assert isinstance(perimeter, float), "Perímetro deve ser float"
    
    def test_sum_areas_multiple_features(self, simple_square_feature):
        """Deve somar áreas de múltiplas features"""
        features = [simple_square_feature, simple_square_feature]
        total = sum_areas(features)
        single_area = calculate_area(simple_square_feature)
        
        # Deve ser aproximadamente o dobro
        assert abs(total - (single_area * 2)) < 1, "Soma deve ser dobro"
    
    def test_sum_areas_empty(self):
        """Soma de lista vazia deve ser 0"""
        total = sum_areas([])
        assert total == 0, "Lista vazia deve somar 0"
    
    def test_get_building_details(self, simple_square_feature):
        """Deve retornar detalhes completos do edifício"""
        details = get_building_details(simple_square_feature)
        
        assert "id" in details
        assert "name" in details
        assert "area_m2" in details
        assert "perimeter_m" in details
        assert "centroid" in details
        
        assert details["area_m2"] > 0
        assert details["perimeter_m"] > 0
        assert details["centroid"] is not None
    
    def test_validate_feature_valid(self, simple_square_feature):
        """Deve validar feature válida como OK"""
        is_valid, msg = validate_feature(simple_square_feature)
        assert is_valid is True, f"Feature válida deve passar validação. Msg: {msg}"
        assert msg == "OK"
    
    def test_validate_feature_invalid_no_geometry(self, invalid_feature):
        """Deve rejeitar feature sem geometry"""
        is_valid, msg = validate_feature(invalid_feature)
        assert is_valid is False
        assert "Geometry" in msg or "None" in msg
    
    def test_validate_feature_empty_geometry(self):
        """Deve rejeitar feature com geometry vazia"""
        feature = {
            "id": 3,
            "geometry": {
                "type": "Polygon",
                "coordinates": []
            }
        }
        is_valid, msg = validate_feature(feature)
        assert is_valid is False


class TestOSMFetcher:
    """Testes para busca de dados OSM"""
    
    def test_get_cities_list(self):
        """Deve retornar lista de cidades"""
        from backend.osm_fetcher import get_cities_list
        
        cities = get_cities_list()
        assert isinstance(cities, list)
        assert len(cities) > 0
        assert "Viseu" in cities


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
