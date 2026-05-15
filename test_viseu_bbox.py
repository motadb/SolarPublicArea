#!/usr/bin/env python3
"""Test new Viseu bounding box"""

from backend.osm_fetcher import fetch_buildings
import json

print("🔍 Buscando edifícios com nova bounding box...")
data = fetch_buildings('Viseu', use_cache=False)

print(f"\n✅ Total de features: {len(data['features'])}")

if data['features']:
    first = data['features'][0]
    print(f"\nPrimeira feature:")
    print(f"  - Nome: {first.get('properties', {}).get('name', 'N/A')}")
    print(f"  - Tipo: {first.get('properties', {}).get('building', 'N/A')}")
    
    # Amostra de 5 primeiras
    names = [f.get('properties', {}).get('name', 'unnamed') for f in data['features'][:5]]
    print(f"\nPrimeiros 5 edifícios:")
    for name in names:
        print(f"  - {name}")
else:
    print("❌ Nenhum edifício encontrado!")
