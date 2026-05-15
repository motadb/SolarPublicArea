"""
Test Flask API Endpoints
"""

import pytest
import json
from backend.app import app


@pytest.fixture
def client():
    """Criar cliente de teste Flask"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client


class TestAPIEndpoints:
    """Testes para endpoints da API Flask"""
    
    def test_index_page_loads(self, client):
        """Deve carregar página inicial"""
        response = client.get('/')
        assert response.status_code == 200
        assert b'Solar Public Area' in response.data
    
    def test_api_cities_endpoint(self, client):
        """Deve retornar lista de cidades via API"""
        response = client.get('/api/cities')
        
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'ok'
        assert 'cities' in data
        assert isinstance(data['cities'], list)
        assert len(data['cities']) > 0
        assert 'Viseu' in data['cities']
    
    def test_api_buildings_endpoint_viseu(self, client):
        """Deve retornar edifícios de Viseu"""
        response = client.get('/api/buildings?city=Viseu&limit=5')
        
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert 'features' in data
        assert data['city'] == 'Viseu'
        assert 'total_features' in data
    
    def test_api_buildings_limit_parameter(self, client):
        """Deve respeitar parâmetro limit"""
        response = client.get('/api/buildings?city=Viseu&limit=3')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        
        # Se houver features, não deve ser mais que o limit
        if data['total_features'] > 0:
            assert data['total_features'] <= 3
    
    def test_api_calculate_empty_selection(self, client):
        """POST sem edifícios deve retornar erro"""
        response = client.post(
            '/api/calculate',
            data=json.dumps({
                'city': 'Viseu',
                'building_ids': []
            }),
            content_type='application/json'
        )
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert data['status'] == 'error'
    
    def test_api_calculate_no_json(self, client):
        """POST sem JSON deve retornar erro"""
        response = client.post('/api/calculate')
        
        # Flask retorna 415 (Unsupported Media Type) quando não há Content-Type: application/json
        assert response.status_code in [400, 415]
    
    def test_map_page_with_city(self, client):
        """Deve carregar página do mapa com cidade"""
        response = client.get('/map?city=Viseu')
        
        assert response.status_code == 200
        assert b'Viseu' in response.data
    
    def test_404_not_found(self, client):
        """Deve retornar 404 para rota inexistente"""
        response = client.get('/rota-inexistente')
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert data['status'] == 'error'


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
