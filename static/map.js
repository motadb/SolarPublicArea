/**
 * Map.js - Lógica do mapa interativo com Leaflet
 */

console.log('🚀 MAP.JS CARREGADO - Inicializando...');

var leafletMap;  // ALTERADO PARA VAR: para ser acessível em window
var geoJsonLayer;
var selectedBuildings = new Set(); // Armazenar IDs dos edifícios selecionados
var allFeatures = []; // Armazenar todas as features carregadas
var layersMap = {}; // Mapear IDs de features para layers

// Estilos para polígonos
const STYLES = {
    default: {
        color: '#0066cc',      // Azul forte para ver bem
        weight: 2,
        opacity: 0.9,
        fillColor: '#0099ff',  // Azul claro
        fillOpacity: 0.4
    },
    selected: {
        color: '#ff6600',      // Laranja para selecionados
        weight: 3,
        opacity: 1,
        fillColor: '#ffff00',  // Amarelo
        fillOpacity: 0.7
    },
    hover: {
        color: '#0066cc',
        weight: 2,
        opacity: 1,
        fillColor: '#66ccff',  // Azul mais claro
        fillOpacity: 0.6
    }
};

/**
 * Coordenadas de cidades português
 */
const CITY_COORDINATES = {
    'Viseu': [40.6610, -7.9097],
    'Porto': [41.1579, -8.6291],
    'Lisboa': [38.7223, -9.1393],
    'Covilhã': [40.2854, -7.5019],
    'Guarda': [40.5378, -7.2683],
    'Celorico da Beira': [40.4567, -7.4783],
    'Aveiro': [40.6448, -8.6553],
    'Braga': [41.5454, -8.4265],
    'Coimbra': [40.2838, -8.4953],
    'Faro': [37.0141, -7.9365]
};

/**
 * Inicializar o mapa
 */
function initMap() {
    console.log('🗺️ Inicializando mapa...');
    console.log(`🏙️ Cidade selecionada: ${CITY}`);
    
    // Obter coordenadas para a cidade (fallback para Viseu se não encontrada)
    const cityCoord = CITY_COORDINATES[CITY] || CITY_COORDINATES['Viseu'];
    console.log(`📍 Coordenadas da cidade: [${cityCoord[0]}, ${cityCoord[1]}]`);
    console.log(`   CITY_COORDINATES["${CITY}"] = ${JSON.stringify(CITY_COORDINATES[CITY])}`);
    console.log(`   Fallback used: ${CITY_COORDINATES[CITY] ? 'No' : 'Yes'}`);
    
    // Criar mapa centrado na cidade
    console.log(`🔄 Calling L.map('map')...`);
    leafletMap = L.map('map').setView(cityCoord, 15);
    console.log(`📦 L.map returned: ${leafletMap ? leafletMap.constructor.name : 'null'}`);
    console.log(`✅ Mapa criado. Iniciado em: ${JSON.stringify({lat: leafletMap.getCenter().lat.toFixed(4), lng: leafletMap.getCenter().lng.toFixed(4), zoom: leafletMap.getZoom()})}`);
    
    // Adicionar tile layer (OpenStreetMap)
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19,
        minZoom: 10
    }).addTo(leafletMap);
    
    // Carregar edifícios
    loadBuildings();
}

/**
 * Carregar edifícios do backend
 */
function loadBuildings() {
    console.log(`📍 Carregando edifícios de ${CITY}...`);
    console.log(`   API_BASE: ${API_BASE}`);
    console.log(`   URL: ${API_BASE}/buildings?city=${encodeURIComponent(CITY)}`);
    
    const loadingSpinner = document.getElementById('loading-spinner');
    console.log(`   Loading spinner element found: ${!!loadingSpinner}`);
    loadingSpinner.classList.remove('hidden');
    
    // Safety timeout - force hide spinner after 60 seconds
    const timeoutId = setTimeout(() => {
        console.warn('⏱️ Timeout waiting for buildings data - forcing spinner hide');
        if (loadingSpinner) {
            loadingSpinner.classList.add('hidden');
        }
    }, 60000);
    
    fetch(`${API_BASE}/buildings?city=${encodeURIComponent(CITY)}`)
        .then(response => {
            console.log(`   Response status: ${response.status}`);
            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }
            return response.json();
        })
        .then(data => {
            console.log(`✅ Carregados ${data.total_features} edifícios`);
            console.log(`   Data structure: type=${data.type}, features_count=${data.features.length}`);
            console.log(`   Data keys: ${Object.keys(data).join(', ')}`);
            
            clearTimeout(timeoutId);
            allFeatures = data.features;
            console.log(`   allFeatures set to ${allFeatures.length} features`);
            
            // Renderizar edifícios no mapa
            console.log(`   Calling renderBuildingsOnMap with ${data.features.length} features...`);
            renderBuildingsOnMap(data);
            console.log(`   renderBuildingsOnMap returned successfully`);
            
            // Esconder loading spinner
            console.log(`   Hiding loading spinner...`);
            loadingSpinner.classList.add('hidden');
            console.log(`   Loading spinner hidden!`);
        })
        .catch(error => {
            console.error('❌ Erro ao carregar edifícios:', error);
            console.error('   Error message:', error.message);
            console.error('   Error stack:', error.stack);
            clearTimeout(timeoutId);
            loadingSpinner.classList.add('hidden');
        });
}

/**
 * Renderizar edifícios no mapa apenas com polígonos
 */
function renderBuildingsOnMap(geojson) {
    try {
        console.log(`renderBuildingsOnMap called with ${geojson.features.length} features`);
        
        // Se já existe um layer, remover
        if (geoJsonLayer) {
            console.log('Removing existing GeoJSON layer...');
            leafletMap.removeLayer(geoJsonLayer);
        }
        
        // Criar um FeatureGroup para conter todos os polígonos
        geoJsonLayer = L.featureGroup();
        layersMap = {};
        
        let addedCount = 0;
        geojson.features.forEach((feature) => {
            if (feature.geometry && feature.geometry.type === 'Polygon' && feature.geometry.coordinates) {
                try {
                    // Converter coordenadas de [lon, lat] para [lat, lon]
                    const latLngs = feature.geometry.coordinates[0].map(coord => [coord[1], coord[0]]);
                    
                    const name = feature.properties?.name || `Building ${feature.id}`;
                    
                    // Criar polígono
                    const polygon = L.polygon(latLngs, STYLES.default);
                    
                    // Adicionar popup ao clicar
                    polygon.bindPopup(`<strong>${name}</strong>`, {
                        maxWidth: 300
                    });
                    
                    // Handler para seleção
                    polygon.on('click', (e) => {
                        console.log(`✅ Clicked on ${name} (ID: ${feature.id})`);
                        L.DomEvent.stopPropagation(e);
                        toggleBuildingSelection(feature, polygon);
                    });
                    
                    // Handler para hover
                    polygon.on('mouseover', () => {
                        const featureId = String(feature.id);
                        if (!selectedBuildings.has(featureId)) {
                            polygon.setStyle(STYLES.hover);
                        }
                    });
                    
                    polygon.on('mouseout', () => {
                        const featureId = String(feature.id);
                        if (!selectedBuildings.has(featureId)) {
                            polygon.setStyle(STYLES.default);
                        }
                    });
                    
                    // Adicionar à feature group
                    geoJsonLayer.addLayer(polygon);
                    layersMap[String(feature.id)] = polygon;
                    
                    addedCount++;
                    
                    // Log progress a cada 1000 features
                    if (addedCount % 1000 === 0) {
                        console.log(`   ${addedCount}/${geojson.features.length} polygons added...`);
                    }
                } catch (error) {
                    console.error(`Error adding polygon for feature ${feature.id}:`, error);
                }
            }
        });
        
        // Adicionar feature group ao mapa
        geoJsonLayer.addTo(leafletMap);
        
        console.log(`📊 Total layers in geoJsonLayer: ${geoJsonLayer.getLayers().length}`);
        console.log(`📊 Total items in layersMap: ${Object.keys(layersMap).length}`);
        
        // Tentar fazer zoom aos bounds dos edifícios
        try {
            if (geoJsonLayer.getLayers().length > 0) {
                const bounds = geoJsonLayer.getBounds();
                console.log(`🔍 Map bounds BEFORE fitBounds: ${JSON.stringify({
                    northeast: {lat: bounds._northEast.lat.toFixed(4), lng: bounds._northEast.lng.toFixed(4)},
                    southwest: {lat: bounds._southWest.lat.toFixed(4), lng: bounds._southWest.lng.toFixed(4)}
                })}`);
                leafletMap.fitBounds(bounds, { padding: [50, 50] });
                const newBounds = leafletMap.getBounds();
                console.log(`✅ Map fitted to bounds. New center: ${JSON.stringify({
                    lat: leafletMap.getCenter().lat.toFixed(4),
                    lng: leafletMap.getCenter().lng.toFixed(4),
                    zoom: leafletMap.getZoom()
                })}`);
            } else {
                console.warn('⚠️ No layers found - cannot fit bounds');
            }
        } catch (error) {
            console.error('❌ Error fitting bounds:', error);
        }
        
        console.log(`✅ ${addedCount} polygons added to map!`);
        
    } catch (error) {
        console.error('❌ Error in renderBuildingsOnMap:', error);
        console.error('Error stack:', error.stack);
        throw error;
    }
}

/**
 * Toggle seleção de um edifício
 */
function toggleBuildingSelection(feature, layer) {
    const buildingId = String(feature.id);
    
    if (selectedBuildings.has(buildingId)) {
        // Deselecionar
        selectedBuildings.delete(buildingId);
        layer.setStyle(STYLES.default);
        console.log(`❌ Deseleccionado: ${buildingId}`);
    } else {
        // Selecionar
        selectedBuildings.add(buildingId);
        layer.setStyle(STYLES.selected);
        console.log(`✅ Selecionado: ${buildingId}`);
    }
    
    // Atualizar sidebar
    updateSidebar();
}

/**
 * Limpar todas as seleções
 */
function clearAllSelections() {
    console.log('🗑️ Limpando todas as seleções...');
    
    selectedBuildings.clear();
    
    // Resetar estilo de todos os polígonos
    Object.values(layersMap).forEach(layer => {
        layer.setStyle(STYLES.default);
    });
    
    // Atualizar sidebar
    updateSidebar();
}

/**
 * Atualizar sidebar com informações dos edifícios selecionados
 */
function updateSidebar() {
    // Encontrar features selecionadas
    const selectedFeatures = allFeatures.filter(f => 
        selectedBuildings.has(String(f.id))
    );
    
    // Atualizar a lista de edifícios
    updateBuildingsList(selectedFeatures);
    
    // Atualizar totais
    updateTotals(selectedFeatures);
}

/**
 * Atualizar lista de edifícios no painel
 */
function updateBuildingsList(features) {
    const list = document.getElementById('buildings-list');
    const badge = document.getElementById('count-badge');

    if (badge) {
        badge.textContent = features.length;
    }
    
    if (features.length === 0) {
        list.innerHTML = '<p class="empty-message">Nenhum edifício selecionado</p>';
        return;
    }
    
    // Gerar HTML para cada edifício
    list.innerHTML = features.map(feature => `
        <div class="building-item highlighted" data-id="${feature.id}">
            <div class="building-name">
                ${feature.properties.name || 'Edifício'}
            </div>
            <div class="building-details">
                <div class="building-detail-line">
                    <span class="building-detail-label">ID:</span>
                    <span class="building-detail-value">${feature.id}</span>
                </div>
            </div>
            <button class="building-remove-btn" onclick="removeFromSelection('${feature.id}')">
                ✕ Remover
            </button>
        </div>
    `).join('');
}

/**
 * Remover um edifício específico da seleção
 */
function removeFromSelection(buildingId) {
    console.log(`Removendo ${buildingId} da seleção...`);
    
    selectedBuildings.delete(String(buildingId));
    
    // Atualizar estilo do polígono
    const layer = layersMap[String(buildingId)];
    if (layer) {
        layer.setStyle(STYLES.default);
    }
    
    // Atualizar sidebar
    updateSidebar();
}

/**
 * Atualizar totais
 */
function updateTotals(features) {
    if (features.length === 0) {
        document.getElementById('total-count').textContent = '0';
        document.getElementById('total-area').textContent = '0 m²';
        document.getElementById('total-perimeter').textContent = '0 m';
        return;
    }
    
    // Chamar API para calcular totais
    const buildingIds = features.map(f => f.id);
    
    fetch(`${API_BASE}/calculate`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            city: CITY,
            building_ids: buildingIds
        })
    })
        .then(response => response.json())
        .then(data => {
            if (data.status === 'ok') {
                document.getElementById('total-count').textContent = data.total_buildings;
                document.getElementById('total-area').textContent = `${formatNumber(data.total_area_m2)} m²`;
                document.getElementById('total-perimeter').textContent = `${formatNumber(data.total_perimeter_m)} m`;
                
                console.log(`📊 Totais calculados:`, data);
            }
        })
        .catch(error => {
            console.error('❌ Erro ao calcular totais:', error);
        });
}

/**
 * Formatar números (adicionar separadores de milhares)
 */
function formatNumber(num) {
    if (num === null || num === undefined) return '0';
    return num.toLocaleString('pt-PT', { minimumFractionDigits: 0, maximumFractionDigits: 2 });
}

/**
 * Event listeners
 */
document.addEventListener('DOMContentLoaded', () => {
    // Inicializar mapa quando página carrega
    initMap();
    
    // Botão de limpar tudo
    const clearBtn = document.getElementById('btn-clear-all');
    if (clearBtn) {
        clearBtn.addEventListener('click', clearAllSelections);
    }
});
