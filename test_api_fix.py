#!/usr/bin/env python3
"""Test the fixed Overpass API"""

from backend.osm_fetcher import clear_cache, fetch_buildings

print("🔧 Limpando cache...")
clear_cache('Viseu')

print("🌐 Buscando edifícios reais de Viseu...")
data = fetch_buildings('Viseu', use_cache=False)

print(f"\n✅ Total de edifícios encontrados: {len(data['features'])}")
print(f"📊 Tipo de dados: {data.get('type')}")

if data['features']:
    first = data['features'][0]
    print(f"\n🏢 Primeiro edifício:")
    print(f"  - Propriedades: {first.get('properties', {})}")
    print(f"  - Tipo de geometria: {first.get('geometry', {}).get('type')}")
    if first.get('geometry', {}).get('coordinates'):
        print(f"  - Coordenadas (primeiros 2 pontos): {first['geometry']['coordinates'][0][:2]}")
else:
    print("⚠️ Nenhum edifício encontrado")
