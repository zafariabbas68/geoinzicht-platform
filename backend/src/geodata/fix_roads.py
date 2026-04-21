import sys

# Read the current views.py
with open('views.py', 'r') as f:
    content = f.read()

# Check if get_road_network_data exists and fix it
if 'def get_road_network_data' in content:
    # Replace the problematic function
    import re
    pattern = r'def get_road_network_data\(request\).*?(?=\n@csrf_exempt|\ndef |\Z)'
    replacement = '''def get_road_network_data(request):
    """Road Network - Using Sentinel-1 SAR and urban areas"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        # Use Sentinel-1 SAR data for better road detection
        sentinel1 = ee.ImageCollection('COPERNICUS/S1_GRD') \\
            .filterBounds(netherlands_geom) \\
            .filterDate('2023-01-01', '2023-12-31') \\
            .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV')) \\
            .select('VV') \\
            .mean() \\
            .clip(netherlands_geom)
        
        # Threshold for built-up areas (roads are typically in built-up areas)
        roads = sentinel1.lt(-12).selfMask()
        map_id = roads.getMapId({'min': 1, 'max': 1, 'palette': ['#FF6B6B']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)'''
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)

# Also fix railway function
if 'def get_railway_data' in content:
    pattern = r'def get_railway_data\(request\).*?(?=\n@csrf_exempt|\ndef |\Z)'
    replacement = '''def get_railway_data(request):
    """Railway Network - Using VIIRS nightlights as proxy"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \\
            .filterDate('2023-01-01', '2023-12-31') \\
            .select('avg_rad') \\
            .mean() \\
            .clip(netherlands_geom)
        
        # Extract linear features (potential rail corridors)
        rail_corridors = viirs.gt(8).selfMask()
        map_id = rail_corridors.getMapId({'min': 1, 'max': 1, 'palette': ['#8B4513']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)'''
    
    content = re.sub(pattern, replacement, content, flags=re.DOTALL)

# Write the fixed content back
with open('views.py', 'w') as f:
    f.write(content)

print("✅ Fixed road and railway endpoints")
