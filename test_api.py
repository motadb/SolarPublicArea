#!/usr/bin/env python
"""Test API endpoint"""

import requests
import json

url = 'http://localhost:5000/api/buildings?city=Viseu&limit=500'
print(f'Requesting: {url}')

try:
    response = requests.get(url)
    print(f'Status: {response.status_code}')
    print(f'Content-Type: {response.headers.get("Content-Type")}')
    print(f'Content Length: {len(response.content)}')
    
    data = response.json()
    print(f'JSON keys: {list(data.keys())}')
    print(f'Total features: {data.get("total_features")}')
    print(f'Status: {data.get("status")}')
    
    if data.get('features'):
        print(f'\nFirst 2 features:')
        for i, f in enumerate(data['features'][:2]):
            print(f'\n{i+1}. ID: {f.get("id")}')
            print(f'   Type: {f.get("type")}')
            print(f'   Geometry: {f.get("geometry", {}).get("type")}')
            print(f'   Name: {f.get("properties", {}).get("name")}')
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
