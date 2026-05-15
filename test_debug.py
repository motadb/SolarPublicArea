#!/usr/bin/env python
"""Debug script to test if buildings load correctly"""

import sys
sys.path.insert(0, '.')

from backend.osm_fetcher import fetch_buildings
import json

print("="*60)
print("Testing fetch_buildings function")
print("="*60)

# Try fetching buildings
print("\n1. Fetching buildings from Viseu...")
result = fetch_buildings('Viseu', use_cache=True)

print(f"\n2. Results:")
print(f"   - Type: {result.get('type')}")
print(f"   - Total features: {len(result.get('features', []))}")

if len(result.get('features', [])) > 0:
    print(f"\n3. First 3 buildings:")
    for i, feature in enumerate(result.get('features', [])[:3]):
        print(f"   {i+1}. {feature.get('properties', {}).get('name', 'Unknown')} (ID: {feature.get('id')})")
        print(f"      Geometry: {feature.get('geometry', {}).get('type')}")
else:
    print("\n❌ NO FEATURES FOUND!")

print("\n" + "="*60)
