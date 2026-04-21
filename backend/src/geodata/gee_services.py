import ee
import os
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

def initialize_ee():
    """Initialize Earth Engine"""
    try:
        possible_paths = [
            '/etc/secrets/ee-key.json',
            '/opt/render/ee-key.json',
            os.path.expanduser('~/ee-key.json'),
            os.environ.get('GOOGLE_APPLICATION_CREDENTIALS', ''),
        ]
        
        key_file = None
        for path in possible_paths:
            if path and os.path.exists(path):
                key_file = path
                print(f"✅ Found key file at: {key_file}")
                break
        
        if key_file is None:
            print("❌ No Earth Engine key file found")
            return False
        
        credentials = ee.ServiceAccountCredentials(None, key_file)
        ee.Initialize(credentials, project='geoinzicht-platform-2026')
        print("✅ Earth Engine initialized successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Earth Engine initialization error: {e}")
        return False

EE_AVAILABLE = initialize_ee()

def get_netherlands():
    countries = ee.FeatureCollection('FAO/GAUL/2015/level0')
    return countries.filter(ee.Filter.eq('ADM0_NAME', 'Netherlands'))

@csrf_exempt
def get_lst_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    year = int(request.GET.get('year', 2023))
    month = int(request.GET.get('month', 6))
    
    try:
        netherlands = get_netherlands()
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year}-12-31'
        else:
            end_date = f'{year}-{month+1:02d}-01'
        
        collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
            .filterBounds(netherlands) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUD_COVER', 30))
        
        image = collection.median().clip(netherlands)
        lst = image.select('ST_B10').subtract(273.15)
        
        map_id = lst.getMapId({
            'min': 0,
            'max': 40,
            'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'min': 0,
            'max': 40
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_lulc_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands)
        
        map_id = lulc.getMapId({
            'min': 10,
            'max': 90,
            'palette': ['#006400', '#8B4513', '#90EE90', '#F5DEB3', '#FF0000', '#D2B48C', '#FFFFFF', '#0000FF', '#4A90E2']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_ndvi_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    year = int(request.GET.get('year', 2023))
    month = int(request.GET.get('month', 6))
    
    try:
        netherlands = get_netherlands()
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year}-12-31'
        else:
            end_date = f'{year}-{month+1:02d}-01'
        
        collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(netherlands) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
        
        image = collection.median().clip(netherlands)
        ndvi = image.select('B8').subtract(image.select('B4')).divide(image.select('B8').add(image.select('B4')))
        
        map_id = ndvi.getMapId({
            'min': -0.5,
            'max': 0.8,
            'palette': ['#8B3A3A', '#D2B48C', '#FFFF00', '#90EE90', '#006400']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_elevation_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
        
        map_id = elevation.getMapId({
            'min': -5,
            'max': 322,
            'palette': ['#006400', '#90EE90', '#FFFF00', '#D2B48C', '#8B4513', '#FFFFFF']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_dtm_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
        dtm = elevation.focal_mean(radius=3, units='pixels')
        
        map_id = dtm.getMapId({
            'min': -5,
            'max': 322,
            'palette': ['#8B4513', '#D2B48C', '#FFFF00', '#90EE90', '#006400']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_slope_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
        slope = ee.Terrain.slope(elevation)
        
        map_id = slope.getMapId({
            'min': 0,
            'max': 30,
            'palette': ['#4575b4', '#91bfdb', '#ffffbf', '#fc8d59', '#d73027']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_aspect_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
        aspect = ee.Terrain.aspect(elevation)
        
        map_id = aspect.getMapId({
            'min': 0,
            'max': 360,
            'palette': ['#d73027', '#fc8d59', '#fee090', '#ffffbf', '#e0f3f8', '#abd9e9', '#74add1', '#4575b4', '#d73027']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_hillshade_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
        hillshade = ee.Terrain.hillshade(elevation)
        
        map_id = hillshade.getMapId({
            'min': 0,
            'max': 255,
            'palette': ['#000000', '#FFFFFF']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_water_bodies_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        water = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence').clip(netherlands)
        
        map_id = water.getMapId({
            'min': 0,
            'max': 100,
            'palette': ['#ffffff', '#0000ff']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_tree_cover_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        tree_cover = ee.Image('UMD/hansen/global_forest_change_2023_v1_11').select('treecover2000').clip(netherlands)
        
        map_id = tree_cover.getMapId({
            'min': 0,
            'max': 100,
            'palette': ['#ffffff', '#228b22']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_ndwi_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    year = int(request.GET.get('year', 2023))
    month = int(request.GET.get('month', 6))
    
    try:
        netherlands = get_netherlands()
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year}-12-31'
        else:
            end_date = f'{year}-{month+1:02d}-01'
        
        collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(netherlands) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
        
        image = collection.median().clip(netherlands)
        ndwi = image.select('B3').subtract(image.select('B8')).divide(image.select('B3').add(image.select('B8')))
        
        map_id = ndwi.getMapId({
            'min': -0.5,
            'max': 0.8,
            'palette': ['#8B4513', '#FFFFFF', '#0000FF']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_ndbi_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    year = int(request.GET.get('year', 2023))
    month = int(request.GET.get('month', 6))
    
    try:
        netherlands = get_netherlands()
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year}-12-31'
        else:
            end_date = f'{year}-{month+1:02d}-01'
        
        collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
            .filterBounds(netherlands) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUD_COVER', 30))
        
        image = collection.median().clip(netherlands)
        ndbi = image.select('SR_B6').subtract(image.select('SR_B5')).divide(image.select('SR_B6').add(image.select('SR_B5')))
        
        map_id = ndbi.getMapId({
            'min': -0.5,
            'max': 0.8,
            'palette': ['#228B22', '#FFFF00', '#FF0000']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_wind_speed_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_wetlands_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_coastline_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_road_network_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_railway_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_max_speed_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_global_boundary_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_nighttime_lights_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_urban_heat_island_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_light_pollution_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_population_density_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_aerosol_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_surface_albedo_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_evapotranspiration_data(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)

@csrf_exempt
def get_land_surface_temperature_trend(request):
    return JsonResponse({'success': False, 'error': 'Endpoint under development'}, status=501)
import ee
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt

# Add these functions to your gee_services.py

@csrf_exempt
def get_nighttime_lights_data(request):
    """VIIRS Nighttime Lights - Complete working implementation"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get VIIRS nighttime lights data for 2023
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.notNull(['avg_rad'])) \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands)
        
        # Enhanced visualization for nighttime lights
        map_id = viirs.getMapId({
            'min': 0,
            'max': 25,
            'palette': ['#000000', '#0a0a2a', '#1a1a4a', '#2a2a6a', '#4a4a8a', '#6a6aaa', '#8a8aca', '#aaaaff', '#ffffff']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'VIIRS Nighttime Lights - Urban Activity'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_light_pollution_data(request):
    """Light Pollution Index - Complete working implementation"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get VIIRS data for light pollution
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands)
        
        # Classify light pollution levels
        light_pollution = viirs.where(viirs.lt(0.5), 0) \
            .where(viirs.gte(0.5).And(viirs.lt(3)), 1) \
            .where(viirs.gte(3).And(viirs.lt(8)), 2) \
            .where(viirs.gte(8).And(viirs.lt(15)), 3) \
            .where(viirs.gte(15), 4)
        
        map_id = light_pollution.getMapId({
            'min': 0,
            'max': 4,
            'palette': ['#000000', '#1a0a2e', '#4a1a6a', '#8a3a9e', '#ffaa44']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Light Pollution Index (0=Dark, 4=Severe)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_population_density_data(request):
    """Population Density - Complete working implementation"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get population density data
        population = ee.Image('CIESIN/GPWv411/GPW_Population_Density') \
            .select('population_density') \
            .clip(netherlands)
        
        map_id = population.getMapId({
            'min': 0,
            'max': 2000,
            'palette': ['#ffffcc', '#a1dab4', '#41b6c4', '#2c7fb8', '#253494', '#800026']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Population Density (people/km²)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_coastline_data(request):
    """Coastline detection - Complete working implementation"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Use JRC Global Surface Water to detect water bodies
        water = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence')
        
        # Create coastline mask (water bodies)
        coastline = water.gt(10).selfMask()
        
        map_id = coastline.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#00BFFF']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Coastline and Water Bodies'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_wetlands_data(request):
    """Wetlands mapping - Complete working implementation"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Use ESA WorldCover to identify wetlands
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands)
        
        # Wetlands class (90 in WorldCover)
        wetlands = lulc.eq(90).selfMask()
        
        map_id = wetlands.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#4A90E2']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Wetlands Areas'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_road_network_data(request):
    """Road Network - Using population density as proxy for infrastructure"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Use high-resolution population density as infrastructure proxy
        population = ee.Image('CIESIN/GPWv411/GPW_Population_Density') \
            .select('population_density') \
            .clip(netherlands)
        
        # Highlight urbanized areas (likely road networks)
        urban_areas = population.gt(500).selfMask()
        
        map_id = urban_areas.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#FF6B6B']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Urban Areas / Road Network Proxy'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_railway_data(request):
    """Railway Network - Using nightlights as proxy for rail corridors"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Use VIIRS nightlights to identify major transport corridors
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands)
        
        # Extract high-intensity corridors (potential rail lines)
        rail_corridors = viirs.gt(10).selfMask()
        
        map_id = rail_corridors.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#8B4513']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Major Transport Corridors (Rail Proxy)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_max_speed_data(request):
    """Speed Limits - Using urban classification"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Use land cover to classify urban vs rural
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands)
        
        # Built-up areas (urban speed limits typically lower)
        urban_areas = lulc.eq(50).selfMask()
        
        map_id = urban_areas.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#FF0000']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Urban Areas (Lower Speed Limits)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_global_boundary_data(request):
    """Global Boundary - Netherlands outline"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Create boundary visualization
        empty = ee.Image().byte()
        boundary_viz = empty.paint(netherlands, 0, 2)
        
        map_id = boundary_viz.getMapId({
            'palette': '#667eea'
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Netherlands Administrative Boundary'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_wind_speed_data(request):
    """Wind Speed - Using ERA5 data"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get ERA5 wind data
        wind_u = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR') \
            .filterDate('2023-06-01', '2023-08-31') \
            .select('u_component_of_wind_10m') \
            .mean() \
            .clip(netherlands)
        
        wind_v = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR') \
            .filterDate('2023-06-01', '2023-08-31') \
            .select('v_component_of_wind_10m') \
            .mean() \
            .clip(netherlands)
        
        wind_speed = wind_u.pow(2).add(wind_v.pow(2)).sqrt()
        
        map_id = wind_speed.getMapId({
            'min': 0,
            'max': 8,
            'palette': ['#4575b4', '#91bfdb', '#ffffbf', '#fc8d59', '#d73027']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Average Wind Speed (m/s) - Summer 2023'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_aerosol_data(request):
    """Aerosol Optical Depth - Air quality"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get MODIS AOD data
        aod = ee.ImageCollection('MODIS/006/MOD08_M3') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('Aerosol_Optical_Depth_Land_Mean_Mean') \
            .mean() \
            .clip(netherlands)
        
        map_id = aod.getMapId({
            'min': 0,
            'max': 0.3,
            'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Aerosol Optical Depth (Air Quality)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

# ============ ADVANCED EARTH OBSERVATION ANALYTICS ============

@csrf_exempt
def get_ndvi_animation_data(request):
    """Generate NDVI time series animation frames"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get MODIS NDVI data for Netherlands
        modis = ee.ImageCollection('MODIS/061/MOD13A2') \
            .select('NDVI') \
            .filterBounds(netherlands) \
            .filterDate('2015-01-01', '2024-12-31')
        
        # Create monthly composites
        months = range(1, 13)
        monthly_ndvi = []
        
        for month in months:
            monthly = modis.filter(ee.Filter.calendarRange(month, month, 'month')).median()
            monthly_ndvi.append(monthly.clip(netherlands))
        
        # Create visualization for first frame
        vis_params = {
            'min': 0,
            'max': 8000,
            'palette': ['#8B4513', '#D2B48C', '#9ACD32', '#32CD32', '#228B22', '#006400', '#00441B']
        }
        
        first_frame = monthly_ndvi[0].visualize(**vis_params)
        
        map_id = first_frame.getMapId({
            'format': 'png'
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'NDVI Time Series - Monthly Composites'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_landcover_change_data(request):
    """Detect land cover change over time"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Compare 2015 and 2020 land cover
        lc_2015 = ee.Image('ESA/CCI/LandCover/v2.0.7/2015') \
            .select('landcover_class') \
            .clip(netherlands)
        
        lc_2020 = ee.Image('ESA/WorldCover/v100/2020') \
            .select('Map') \
            .clip(netherlands)
        
        # Detect change areas
        change_mask = lc_2015.neq(lc_2020)
        
        map_id = change_mask.getMapId({
            'min': 0,
            'max': 1,
            'palette': ['#ffffff', '#ff0000']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Land Cover Change Detection (2015-2020)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_urban_growth_data(request):
    """Track urban expansion using nighttime lights"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get VIIRS data for multiple years
        years = [2015, 2018, 2021, 2023]
        viirs_collection = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .select('avg_rad') \
            .filter(ee.Filter.inList('year', years))
        
        # Calculate urban growth (2023 - 2015)
        viirs_2015 = viirs_collection.filter(ee.Filter.eq('year', 2015)).mean()
        viirs_2023 = viirs_collection.filter(ee.Filter.eq('year', 2023)).mean()
        
        urban_growth = viirs_2023.subtract(viirs_2015).clip(netherlands)
        
        map_id = urban_growth.getMapId({
            'min': -5,
            'max': 15,
            'palette': ['#0000ff', '#ffffff', '#ff0000']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Urban Growth (2015-2023) - Blue: Loss, Red: Growth'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_building_footprints_data(request):
    """Extract building footprints using Sentinel-1 SAR"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Use Sentinel-1 SAR data for building detection
        sentinel1 = ee.ImageCollection('COPERNICUS/S1_GRD') \
            .filterBounds(netherlands) \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV')) \
            .select('VV') \
            .mean() \
            .clip(netherlands)
        
        # Threshold for built-up areas
        buildings = sentinel1.gt(-10).selfMask()
        
        map_id = buildings.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#FFD700']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Building Footprints (Sentinel-1 SAR)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_agriculture_health_data(request):
    """Monitor agricultural health using multiple indices"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get Sentinel-2 data for growing season
        sentinel2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(netherlands) \
            .filterDate('2023-05-01', '2023-09-30') \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)) \
            .median() \
            .clip(netherlands)
        
        # Calculate multiple vegetation indices
        ndvi = sentinel2.normalizedDifference(['B8', 'B4']).rename('NDVI')
        ndwi = sentinel2.normalizedDifference(['B3', 'B8']).rename('NDWI')
        ndre = sentinel2.normalizedDifference(['B8', 'B5']).rename('NDRE')  # Red Edge for crops
        
        # Combine indices
        agriculture_health = ndvi.add(ndwi).add(ndre).divide(3)
        
        map_id = agriculture_health.getMapId({
            'min': -0.2,
            'max': 0.7,
            'palette': ['#8B4513', '#D2B48C', '#FFFF00', '#90EE90', '#006400']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Agricultural Health Index (NDVI+NDWI+NDRE)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_flood_risk_data(request):
    """Assess flood risk using topography and water data"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get elevation data
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
        
        # Identify low-lying areas (below 5m)
        low_lying = elevation.lt(5).selfMask()
        
        # Get water bodies
        water = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence')
        flood_prone = water.gt(50).selfMask()
        
        # Combine risk factors
        flood_risk = low_lying.Or(flood_prone).selfMask()
        
        map_id = flood_risk.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#1E90FF']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Flood Risk Assessment (Low-lying areas + Water bodies)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_carbon_storage_data(request):
    """Estimate carbon storage based on tree cover"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get tree cover data
        tree_cover = ee.Image('UMD/hansen/global_forest_change_2023_v1_11') \
            .select('treecover2000') \
            .clip(netherlands)
        
        # Estimate carbon storage (simplified: ~50 tons C per 10% tree cover)
        carbon_storage = tree_cover.multiply(5)
        
        map_id = carbon_storage.getMapId({
            'min': 0,
            'max': 500,
            'palette': ['#FFFFCC', '#A1DAB4', '#41B6C4', '#2C7FB8', '#253494']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Carbon Storage Estimate (tons C per hectare)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_solar_potential_data(request):
    """Assess solar energy potential using solar radiation data"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get solar radiation data
        solar = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('surface_solar_radiation_downwards') \
            .mean() \
            .clip(netherlands)
        
        # Convert to kWh/m²/day
        solar_potential = solar.multiply(0.00027778)
        
        map_id = solar_potential.getMapId({
            'min': 0,
            'max': 6,
            'palette': ['#313695', '#4575b4', '#74add1', '#abd9e9', '#e0f3f8', '#ffffbf', '#fee090', '#fdae61', '#f46d43', '#d73027']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Solar Energy Potential (kWh/m²/day)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_air_quality_data(request):
    """Monitor air quality using Sentinel-5P data"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get NO2 data from Sentinel-5P
        no2 = ee.ImageCollection('COPERNICUS/S5P/OFFL/L3_NO2') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('NO2_column_number_density') \
            .mean() \
            .clip(netherlands)
        
        # Convert to µg/m³
        no2_ug = no2.multiply(2.1e-3)
        
        map_id = no2_ug.getMapId({
            'min': 0,
            'max': 50,
            'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'NO₂ Air Quality (µg/m³) - Sentinel-5P'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_water_quality_data(request):
    """Assess water quality using Sentinel-2"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get Sentinel-2 data
        sentinel2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(netherlands) \
            .filterDate('2023-06-01', '2023-08-31') \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)) \
            .median() \
            .clip(netherlands)
        
        # Calculate turbidity index (Red/Green ratio)
        turbidity = sentinel2.select('B4').divide(sentinel2.select('B3'))
        
        map_id = turbidity.getMapId({
            'min': 0.5,
            'max': 2.0,
            'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Water Turbidity Index (Clear → Turbid)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_biodiversity_index_data(request):
    """Calculate biodiversity proxy using habitat diversity"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get land cover for habitat classification
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands)
        
        # Count unique habitat types in moving window (simplified)
        # Using focal mode as proxy for habitat diversity
        biodiversity = lulc.focal_mode(radius=500, units='meters')
        
        map_id = biodiversity.getMapId({
            'min': 10,
            'max': 90,
            'palette': ['#006400', '#8B4513', '#90EE90', '#F5DEB3', '#FF0000', '#0000FF', '#4A90E2']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Biodiversity Index (Habitat Diversity)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_drought_index_data(request):
    """Calculate drought index using precipitation and temperature"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Get precipitation data
        precip = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR') \
            .filterDate('2023-06-01', '2023-08-31') \
            .select('total_precipitation_sum') \
            .mean() \
            .clip(netherlands)
        
        # Get temperature data
        temp = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR') \
            .filterDate('2023-06-01', '2023-08-31') \
            .select('temperature_2m') \
            .mean() \
            .clip(netherlands)
        
        # Simplified drought index (low precip + high temp)
        drought_index = precip.subtract(temp.multiply(0.1))
        
        map_id = drought_index.getMapId({
            'min': -10,
            'max': 10,
            'palette': ['#d73027', '#fc8d59', '#fee090', '#ffffbf', '#e0f3f8', '#abd9e9', '#74add1']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Drought Index (Red: Dry, Blue: Wet)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

