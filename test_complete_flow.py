#!/usr/bin/env python
"""Complete test of the buildings loading flow"""

import requests
import json
from pathlib import Path

print("="*70)
print("COMPLETE BUILDINGS LOADING TEST")
print("="*70)

url = 'http://localhost:5000/api/buildings?city=Viseu&limit=500'
print(f"\n1. Requesting API: {url}")

try:
    response = requests.get(url, timeout=5)
    print(f"   Status: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"   Content-Type: {response.headers.get('Content-Type')}")
        print(f"\n2. Response structure:")
        print(f"   - Type: {data.get('type')}")
        print(f"   - City: {data.get('city')}")
        print(f"   - Total features: {data.get('total_features')}")
        print(f"   - Has features key: {'features' in data}")
        
        features = data.get('features', [])
        print(f"\n3. Features analysis:")
        print(f"   - Count: {len(features)}")
        
        if len(features) > 0:
            print(f"   - First feature:")
            f = features[0]
            print(f"     * ID: {f.get('id')}")
            print(f"     * Type: {f.get('type')}")
            geom = f.get('geometry', {})
            print(f"     * Geometry type: {geom.get('type')}")
            coords = geom.get('coordinates', [])
            print(f"     * Coordinates: {coords}")
            print(f"     * Properties: {f.get('properties')}")
            
            print(f"\n4. Valid GeoJSON Check:")
            print(f"   - Coordinates not empty: {len(coords) > 0}")
            if coords:
                print(f"   - First coord: {coords[0]}")
        else:
            print(f"   ❌ NO FEATURES RETURNED!")
        
        # Save to file for inspection
        output_file = Path("test_buildings_response.json")
        with open(output_file, 'w') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"\n✅ Response saved to {output_file}")
        
    else:
        print(f"   ❌ Error: {response.status_code}")
        print(f"   Response: {response.text[:500]}")
        
except Exception as e:
    print(f"   ❌ Exception: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "="*70)
