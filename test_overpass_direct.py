#!/usr/bin/env python3
"""Direct Overpass API test"""

import requests

query = """[out:json];
(
  way["building"](40.5,-7.5,40.8,-7.0);
  relation["building"](40.5,-7.5,40.8,-7.0);
);
out body geom;"""

url = "https://overpass-api.de/api/interpreter"

headers = {
    'Accept': 'application/json',
    'Content-Type': 'application/x-www-form-urlencoded; charset=utf-8',
    'User-Agent': 'SolarPublicArea/1.0'
}

print("🌐 Testing Overpass API directly...")
print(f"URL: {url}")
print(f"Headers: {headers}")
print(f"Query:\n{query}\n")

try:
    response = requests.post(url, data=query, headers=headers, timeout=60)
    print(f"✅ Response Status: {response.status_code}")
    print(f"📦 Response Length: {len(response.text)} bytes")
    print(f"📋 Response Headers: {dict(response.headers)}")
    
    if response.status_code == 200:
        data = response.json()
        print(f"\n✅ API returned valid JSON")
        print(f"Elements found: {len(data.get('elements', []))}")
        
        # Count building elements
        ways = [e for e in data.get('elements', []) if e.get('type') == 'way' and 'tags' in e]
        relations = [e for e in data.get('elements', []) if e.get('type') == 'relation' and 'tags' in e]
        
        print(f"  - Ways (buildings): {len(ways)}")
        print(f"  - Relations (buildings): {len(relations)}")
        
        if ways:
            print(f"\nFirst way: {ways[0]}")
    else:
        print(f"\n❌ API Error Response:")
        print(response.text[:500])
        
except Exception as e:
    print(f"❌ Error: {type(e).__name__}: {e}")
