#!/usr/bin/env python
"""Test script to debug fetch_buildings function"""

from backend.osm_fetcher import fetch_buildings, clear_cache
import json

print("=" * 60)
print("🔍 Testing fetch_buildings function")
print("=" * 60)

# Limpar cache para forçar nova query
print("\n1. Clearing cache...")
clear_cache('Viseu')

# Tentar buscar edifícios
print("\n2. Fetching buildings from Overpass API (no cache)...")
result = fetch_buildings('Viseu', use_cache=False)

print(f"\n3. Results:")
print(f"   - Type: {result.get('type')}")
print(f"   - Total features: {len(result.get('features', []))}")

if len(result.get('features', [])) > 0:
    print(f"\n4. First feature sample:")
    first = result['features'][0]
    print(f"   - Type: {first.get('type')}")
    print(f"   - ID: {first.get('id')}")
    print(f"   - Properties: {first.get('properties', {})}")
else:
    print("\n⚠️ ERROR: No features returned!")
    print("   This means either:")
    print("   - Overpass API is down or slow")
    print("   - Bounding box is incorrect")
    print("   - There are no buildings in the area")

# Try with cache
print("\n5. Trying with cache...")
result2 = fetch_buildings('Viseu', use_cache=True)
print(f"   - Total features (with cache): {len(result2.get('features', []))}")
