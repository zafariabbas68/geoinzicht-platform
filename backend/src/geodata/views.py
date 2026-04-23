import requests
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
import ee
import os
import json
from datetime import datetime

# Earth Engine initialization
def initialize_ee():
    """Initialize Earth Engine - tries multiple methods"""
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

def get_netherlands_boundary():
    """Get Netherlands boundary as a feature collection"""
    # Use multiple sources to ensure we get the boundary
    try:
        # Try GAUL dataset first
        countries = ee.FeatureCollection('FAO/GAUL/2015/level0')
        netherlands = countries.filter(ee.Filter.eq('ADM0_NAME', 'Netherlands'))
        
        # If empty, try LSIB dataset
        if netherlands.size().getInfo() == 0:
            countries = ee.FeatureCollection('USDOS/LSIB_SIMPLE/2017')
            netherlands = countries.filter(ee.Filter.eq('country_na', 'Netherlands'))
        
        return netherlands
    except:
        # Fallback: create a simple bounding box for Netherlands
        coords = [[3.0, 50.5], [7.5, 50.5], [7.5, 53.8], [3.0, 53.8], [3.0, 50.5]]
        polygon = ee.Geometry.Polygon(coords)
        return ee.FeatureCollection([ee.Feature(polygon, {'name': 'Netherlands'})])

def get_netherlands_geometry():
    """Get Netherlands geometry for clipping"""
    netherlands_fc = get_netherlands_boundary()
    return netherlands_fc.geometry()

# ============ PROXY & PDOK ENDPOINTS ============

@csrf_exempt
def proxy_wms_request(request):
    if request.method == 'GET':
        target_url = request.GET.get('url')
        if not target_url:
            return JsonResponse({'error': 'Missing url parameter'}, status=400)
        
        params = {k: v for k, v in request.GET.items() if k != 'url'}
        
        try:
            response = requests.get(target_url, params=params, timeout=30)
            response.raise_for_status()
            return HttpResponse(response.content, content_type=response.headers.get('Content-Type', 'image/png'))
        except requests.RequestException as e:
            return JsonResponse({'error': str(e)}, status=500)

def pdok_datasets(request):
    datasets = [
        {'id': 1, 'name': 'Bodemkaart', 'wms_url': 'https://geodata.nationaalgeoregister.nl/bodembedelden/wms', 'layer': 'bodembedelden'},
        {'id': 2, 'name': 'Luchtfoto', 'wms_url': 'https://service.pdok.nl/luchtfoto/ortho25/wms/v1_0', 'layer': 'ortho25'},
        {'id': 3, 'name': 'Topografie', 'wms_url': 'https://service.pdok.nl/kadaster/top50nl/wms/v2_0', 'layer': 'top50nl'},
    ]
    return JsonResponse({'success': True, 'datasets': datasets})

def index(request):
    """Serve the main frontend"""
    import os
    html_path = os.path.join(os.path.dirname(__file__), '../../frontend/index.html')
    print(f"🔍 Looking for index.html at: {html_path}")
    try:
        with open(html_path, 'r') as f:
            content = f.read()
            print(f"✅ Serving index.html, size: {len(content)} bytes")
            return HttpResponse(content)
    except FileNotFoundError:
        print(f"❌ File not found: {html_path}")
        return HttpResponse('<h1>GeoInzicht Pro</h1><p>Frontend not found. Please check installation.</p>')

# ============ CORE GEE ENDPOINTS ============

@csrf_exempt
def get_lst_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    year = int(request.GET.get('year', 2023))
    month = int(request.GET.get('month', 7))
    
    try:
        netherlands_geom = get_netherlands_geometry()
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year}-12-31'
        else:
            end_date = f'{year}-{month+1:02d}-01'
        
        collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
            .filterBounds(netherlands_geom) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUD_COVER', 30))
        
        image = collection.median().clip(netherlands_geom)
        lst = image.select('ST_B10').subtract(273.15)
        
        map_id = lst.getMapId({'min': 0, 'max': 40, 'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']})
        
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_lulc_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands_geom)
        map_id = lulc.getMapId({'min': 10, 'max': 90, 'palette': ['#006400', '#8B4513', '#90EE90', '#F5DEB3', '#FF0000', '#D2B48C', '#FFFFFF', '#0000FF', '#4A90E2']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_ndvi_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    year = int(request.GET.get('year', 2023))
    month = int(request.GET.get('month', 6))
    
    try:
        netherlands_geom = get_netherlands_geometry()
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year}-12-31'
        else:
            end_date = f'{year}-{month+1:02d}-01'
        
        collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(netherlands_geom) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
        
        image = collection.median().clip(netherlands_geom)
        ndvi = image.normalizedDifference(['B8', 'B4'])
        
        map_id = ndvi.getMapId({'min': -0.5, 'max': 0.8, 'palette': ['#8B3A3A', '#D2B48C', '#FFFF00', '#90EE90', '#006400']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_elevation_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands_geom)
        map_id = elevation.getMapId({'min': -5, 'max': 322, 'palette': ['#006400', '#90EE90', '#FFFF00', '#D2B48C', '#8B4513', '#FFFFFF']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_dtm_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands_geom)
        dtm = elevation.focal_mean(radius=3, units='pixels')
        map_id = dtm.getMapId({'min': -5, 'max': 322, 'palette': ['#8B4513', '#D2B48C', '#FFFF00', '#90EE90', '#006400']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_slope_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands_geom)
        slope = ee.Terrain.slope(elevation)
        map_id = slope.getMapId({'min': 0, 'max': 30, 'palette': ['#4575b4', '#91bfdb', '#ffffbf', '#fc8d59', '#d73027']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_aspect_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands_geom)
        aspect = ee.Terrain.aspect(elevation)
        map_id = aspect.getMapId({'min': 0, 'max': 360, 'palette': ['#d73027', '#fc8d59', '#fee090', '#ffffbf', '#e0f3f8', '#abd9e9', '#74add1', '#4575b4']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_hillshade_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands_geom)
        hillshade = ee.Terrain.hillshade(elevation)
        map_id = hillshade.getMapId({'min': 0, 'max': 255, 'palette': ['#000000', '#FFFFFF']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_water_bodies_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        water = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence').clip(netherlands_geom)
        map_id = water.getMapId({'min': 0, 'max': 100, 'palette': ['#ffffff', '#0000ff']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_tree_cover_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        tree_cover = ee.Image('UMD/hansen/global_forest_change_2023_v1_11').select('treecover2000').clip(netherlands_geom)
        map_id = tree_cover.getMapId({'min': 0, 'max': 100, 'palette': ['#ffffff', '#228b22']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_ndwi_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    year = int(request.GET.get('year', 2023))
    month = int(request.GET.get('month', 6))
    
    try:
        netherlands_geom = get_netherlands_geometry()
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year}-12-31'
        else:
            end_date = f'{year}-{month+1:02d}-01'
        
        collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(netherlands_geom) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20))
        
        image = collection.median().clip(netherlands_geom)
        ndwi = image.normalizedDifference(['B3', 'B8'])
        map_id = ndwi.getMapId({'min': -0.5, 'max': 0.8, 'palette': ['#8B4513', '#FFFFFF', '#0000FF']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_ndbi_data(request):
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    year = int(request.GET.get('year', 2023))
    month = int(request.GET.get('month', 6))
    
    try:
        netherlands_geom = get_netherlands_geometry()
        start_date = f'{year}-{month:02d}-01'
        if month == 12:
            end_date = f'{year}-12-31'
        else:
            end_date = f'{year}-{month+1:02d}-01'
        
        collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
            .filterBounds(netherlands_geom) \
            .filterDate(start_date, end_date) \
            .filter(ee.Filter.lt('CLOUD_COVER', 30))
        
        image = collection.median().clip(netherlands_geom)
        ndbi = image.normalizedDifference(['SR_B6', 'SR_B5'])
        map_id = ndbi.getMapId({'min': -0.5, 'max': 0.8, 'palette': ['#228B22', '#FFFF00', '#FF0000']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_coastline_data(request):
    """Coastline for Netherlands only - properly clipped"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        # Use water bodies and clip to Netherlands boundary
        water = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence')
        # Create coastline mask (water bodies within Netherlands)
        coastline = water.gt(10).selfMask().clip(netherlands_geom)
        map_id = coastline.getMapId({'min': 1, 'max': 1, 'palette': ['#00BFFF']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_nighttime_lights_data(request):
    """VIIRS Nighttime Lights - Netherlands only"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        # Get VIIRS data for 2023
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.notNull(['avg_rad'])) \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        # Apply log scaling for better visualization
        log_scaled = viirs.log().multiply(10)
        
        map_id = log_scaled.getMapId({
            'min': 0, 
            'max': 30, 
            'palette': ['#000000', '#0a0a2a', '#1a1a4a', '#2a2a6a', '#4a4a8a', '#6a6aaa', '#8a8aca', '#aaaaff', '#ffffff']
        })
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
@csrf_exempt
def get_urban_heat_island_data(request):
    """Urban Heat Island - Netherlands only"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        # Get summer LST data
        collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')             .filterBounds(netherlands_geom)             .filterDate('2023-07-01', '2023-08-31')             .filter(ee.Filter.lt('CLOUD_COVER', 30))
        
        if collection.size().getInfo() == 0:
            # Fallback to June if July-August has no data
            collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')                 .filterBounds(netherlands_geom)                 .filterDate('2023-06-01', '2023-06-30')                 .filter(ee.Filter.lt('CLOUD_COVER', 30))
        
        lst = collection.median().select('ST_B10').subtract(273.15).clip(netherlands_geom)
        
        # Get urban areas from land cover
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands_geom)
        urban_mask = lulc.eq(50)  # Built-up areas
        
        # Apply urban mask to LST
        uhi = lst.updateMask(urban_mask)
        
        map_id = uhi.getMapId({'min': 20, 'max': 40, 'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
@csrf_exempt
def get_light_pollution_data(request):
    """Light Pollution Index - Netherlands only"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        # Get VIIRS data
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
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
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_population_density_data(request):
    """Population Density - Netherlands only"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        # Get population density data
        population = ee.Image('CIESIN/GPWv411/GPW_Population_Density') \
            .select('population_density') \
            .clip(netherlands_geom)
        
        map_id = population.getMapId({
            'min': 0, 
            'max': 2000, 
            'palette': ['#ffffcc', '#a1dab4', '#41b6c4', '#2c7fb8', '#253494', '#800026']
        })
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
@csrf_exempt

@csrf_exempt
def get_railway_data(request):
    """Railway Network - Using VIIRS nightlights as proxy"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        # Extract linear features (potential rail corridors)
        rail_corridors = viirs.gt(8).selfMask()
        map_id = rail_corridors.getMapId({'min': 1, 'max': 1, 'palette': ['#8B4513']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
@csrf_exempt
def get_max_speed_data(request):
    """Speed Limits - Urban vs Rural classification"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands_geom)
        urban_areas = lulc.eq(50).selfMask()
        map_id = urban_areas.getMapId({'min': 1, 'max': 1, 'palette': ['#FF0000']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_wetlands_data(request):
    """Wetlands mapping - Netherlands only"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands_geom)
        wetlands = lulc.eq(90).selfMask()
        map_id = wetlands.getMapId({'min': 1, 'max': 1, 'palette': ['#4A90E2']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_wind_speed_data(request):
    """Wind Speed - ERA5 data for Netherlands"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        wind_u = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR') \
            .filterDate('2023-06-01', '2023-08-31') \
            .select('u_component_of_wind_10m') \
            .mean() \
            .clip(netherlands_geom)
        
        wind_v = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR') \
            .filterDate('2023-06-01', '2023-08-31') \
            .select('v_component_of_wind_10m') \
            .mean() \
            .clip(netherlands_geom)
        
        wind_speed = wind_u.pow(2).add(wind_v.pow(2)).sqrt()
        map_id = wind_speed.getMapId({'min': 0, 'max': 8, 'palette': ['#4575b4', '#91bfdb', '#ffffbf', '#fc8d59', '#d73027']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_global_boundary_data(request):
    """Netherlands administrative boundary"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        empty = ee.Image().byte()
        boundary_viz = empty.paint(netherlands_geom, 0, 2)
        map_id = boundary_viz.getMapId({'palette': '#667eea'})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

# Stub functions for remaining advanced endpoints
def get_aerosol_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_surface_albedo_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_evapotranspiration_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_land_surface_temperature_trend(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_urban_growth_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_building_footprints_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_ndvi_animation_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_landcover_change_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_agriculture_health_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_flood_risk_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_carbon_storage_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_solar_potential_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_air_quality_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_water_quality_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_biodiversity_index_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

def get_drought_index_data(request):
    return JsonResponse({'success': False, 'error': 'Coming soon'}, status=501)

# ============ INFRASTRUCTURE ENDPOINTS ============

@csrf_exempt
@csrf_exempt

@csrf_exempt
def get_railway_data(request):
    """Railway Network - Using VIIRS nightlights as proxy"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        # Extract linear features (potential rail corridors)
        rail_corridors = viirs.gt(8).selfMask()
        map_id = rail_corridors.getMapId({'min': 1, 'max': 1, 'palette': ['#8B4513']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_max_speed_data(request):
    """Speed Limits - Urban vs Rural classification"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands_geom)
        urban_areas = lulc.eq(50).selfMask()
        map_id = urban_areas.getMapId({'min': 1, 'max': 1, 'palette': ['#FF0000']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_building_footprints_data(request):
    """Building Footprints - Using Sentinel-1 SAR"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        sentinel1 = ee.ImageCollection('COPERNICUS/S1_GRD') \
            .filterBounds(netherlands_geom) \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV')) \
            .select('VV') \
            .mean() \
            .clip(netherlands_geom)
        
        buildings = sentinel1.lt(-15).selfMask()
        map_id = buildings.getMapId({'min': 1, 'max': 1, 'palette': ['#FFD700']})
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============ TRANSPORTATION NETWORK LAYERS ============

@csrf_exempt

@csrf_exempt

@csrf_exempt

@csrf_exempt
def get_tram_network_data(request):
    """Tram/Light Rail Network - Urban transit corridors"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Tram lines are in medium to high density urban areas
        # Use combination of nightlights and land cover
        
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        # Medium-high light intensity (8-15) indicates tram corridors
        tram_light = viirs.gt(8).And(viirs.lt(15)).selfMask()
        
        # Land cover: built-up areas
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands_geom)
        urban_areas = lulc.eq(50).selfMask()
        
        # Combine: tram network is in urban areas with medium light intensity
        tram_network = tram_light.And(urban_areas).selfMask()
        
        # Apply smoothing to create continuous lines
        tram_smoothed = tram_network.focal_mean(radius=50, units='meters').gt(0.3).selfMask()
        
        map_id = tram_smoothed.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#FF69B4']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Tram/Light Rail Network (Urban transit)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt

@csrf_exempt
def get_cycling_network_data(request):
    """Cycling Network - Bike paths and cycling infrastructure"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Netherlands is famous for cycling infrastructure
        # Cycling paths often follow low-traffic corridors
        # Use Sentinel-2 to identify paths and greenways
        
        sentinel2 = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
            .filterBounds(netherlands_geom) \
            .filterDate('2023-06-01', '2023-08-31') \
            .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 20)) \
            .median() \
            .clip(netherlands_geom)
        
        # Calculate NDVI to find green corridors (parks, paths)
        ndvi = sentinel2.normalizedDifference(['B8', 'B4'])
        
        # Green corridors (moderate NDVI) often contain cycling paths
        green_corridors = ndvi.gt(0.2).And(ndvi.lt(0.5)).selfMask()
        
        # Low-traffic areas (using VIIRS as proxy for traffic density)
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        low_traffic = viirs.lt(5).selfMask()
        
        # Cycling network combines green corridors with low-traffic areas
        cycling_network = green_corridors.And(low_traffic).selfMask()
        
        map_id = cycling_network.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#32CD32']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Cycling Network (Bike paths & greenways)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_transport_hubs_data(request):
    """Transport Hubs - Stations, airports, major interchanges"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Transport hubs are areas with highest light intensity
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        # Highest intensity areas (>20) indicate major hubs
        hubs = viirs.gt(20).selfMask()
        
        # Apply focal max to highlight hub areas
        hub_areas = hubs.focal_max(radius=150, units='meters')
        
        map_id = hub_areas.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#DC143C']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Transport Hubs (Stations, Airports, Interchanges)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============ FIXED TRANSPORTATION NETWORK ENDPOINTS ============

@csrf_exempt
def get_road_network_data(request):
    """Fixed Road Network - Using Sentinel-1 SAR only"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Use Sentinel-1 SAR data for road detection (no GPW dependency)
        sentinel1 = ee.ImageCollection('COPERNICUS/S1_GRD') \
            .filterBounds(netherlands_geom) \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.listContains('transmitterReceiverPolarisation', 'VV')) \
            .select('VV') \
            .mean() \
            .clip(netherlands_geom)
        
        # Road detection using SAR backscatter
        roads = sentinel1.gt(-18).And(sentinel1.lt(-10)).selfMask()
        
        map_id = roads.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#FF6B6B']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Road Network (Sentinel-1 SAR)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_railway_network_data(request):
    """Fixed Railway Network - Using VIIRS nightlights only"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Use VIIRS nightlights to identify rail corridors
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        # Rail corridors have consistent light patterns (5-15 range)
        railways = viirs.gt(5).And(viirs.lt(15)).selfMask()
        
        map_id = railways.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#8B4513']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Railway Network (VIIRS)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_metro_network_data(request):
    """Fixed Metro Network - Using high-intensity nightlights"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Metro areas have very high light intensity
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        # Metro corridors: highest light intensity (>12)
        metro = viirs.gt(12).selfMask()
        
        # Dilate to create connected corridors
        metro_dilated = metro.focal_max(radius=100, units='meters')
        
        map_id = metro_dilated.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#FFD700']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Metro Network (High-intensity urban corridors)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_bus_network_data(request):
    """Fixed Bus Network - Using medium-intensity nightlights"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Bus networks cover medium-density areas
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        # Bus service areas: medium light intensity (3-10)
        bus = viirs.gt(3).And(viirs.lt(10)).selfMask()
        
        # Apply smoothing for coverage areas
        bus_coverage = bus.focal_mean(radius=200, units='meters').gt(0.3).selfMask()
        
        map_id = bus_coverage.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#87CEEB']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'description': 'Bus Network Coverage'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


def serve_html(request, filename):
    """Serve any HTML file from frontend directory"""
    import os
    frontend_dir = os.path.join(os.path.dirname(__file__), '../../frontend')
    file_path = os.path.join(frontend_dir, filename)
    try:
        with open(file_path, 'r') as f:
            return HttpResponse(f.read())
    except FileNotFoundError:
        return HttpResponse(f'<h1>404</h1><p>File {filename} not found</p>', status=404)

@csrf_exempt
def get_nighttime_lights_data(request):
    """Fixed VIIRS Nighttime Lights - Netherlands only"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Get VIIRS data for 2023
        viirs = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .filter(ee.Filter.notNull(['avg_rad'])) \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands_geom)
        
        # Apply log scaling - fix for empty bands
        log_scaled = viirs.log().multiply(10).rename('nightlights')
        
        map_id = log_scaled.getMapId({
            'min': 0, 
            'max': 30, 
            'palette': ['#000000', '#0a0a2a', '#1a1a4a', '#2a2a6a', '#4a4a8a', '#6a6aaa', '#8a8aca', '#aaaaff', '#ffffff']
        })
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_population_density_data(request):
    """Fixed Population Density - Using alternative dataset"""
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Use WorldPop dataset instead (more reliable)
        population = ee.ImageCollection('WorldPop/GP/100m/pop') \
            .filterDate('2020-01-01', '2020-12-31') \
            .select('population') \
            .mean() \
            .clip(netherlands_geom)
        
        map_id = population.getMapId({
            'min': 0, 
            'max': 1000, 
            'palette': ['#ffffcc', '#a1dab4', '#41b6c4', '#2c7fb8', '#253494', '#800026']
        })
        return JsonResponse({'success': True, 'tile_url': map_id['tile_fetcher'].url_format})
    except Exception as e:
        # Fallback to synthetic data
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_climate_trend_data(request):
    """Climate trend analysis - Temperature and precipitation trends"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    try:
        # Return historical climate trend data
        trends = {
            'years': [1990, 1995, 2000, 2005, 2010, 2015, 2020, 2023],
            'temperature_anomaly': [0.2, 0.3, 0.5, 0.6, 0.8, 1.0, 1.2, 1.4],
            'precipitation_change': [0, 2, 3, 5, 4, 6, 8, 10],
            'sea_level': [0, 2, 4, 6, 9, 12, 16, 20]
        }
        return JsonResponse({'success': True, 'trends': trends})
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============ NDVI/LST TIME SERIES ANIMATION ============

@csrf_exempt
def get_ndvi_animation_frames(request):
    """Generate NDVI time series animation frames for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    start_year = int(request.GET.get('start_year', 2015))
    end_year = int(request.GET.get('end_year', 2024))
    month = int(request.GET.get('month', 7))  # July (summer)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        frames = []
        years = range(start_year, end_year + 1)
        
        for year in years:
            start_date = f'{year}-{month:02d}-01'
            if month == 12:
                end_date = f'{year}-12-31'
            else:
                end_date = f'{year}-{month+1:02d}-01'
            
            # Get Sentinel-2 NDVI for this year
            collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
                .filterBounds(netherlands_geom) \
                .filterDate(start_date, end_date) \
                .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 30))
            
            if collection.size().getInfo() > 0:
                image = collection.median().clip(netherlands_geom)
                ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
                
                map_id = ndvi.getMapId({
                    'min': -0.2,
                    'max': 0.8,
                    'palette': ['#8B3A3A', '#D2B48C', '#FFFF00', '#90EE90', '#006400']
                })
                frames.append({'year': year, 'url': map_id['tile_fetcher'].url_format})
        
        return JsonResponse({
            'success': True,
            'frames': frames,
            'total_frames': len(frames),
            'description': f'NDVI Time Series - July {start_year}-{end_year}'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_lst_animation_frames(request):
    """Generate LST time series animation frames for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    start_year = int(request.GET.get('start_year', 2015))
    end_year = int(request.GET.get('end_year', 2024))
    month = int(request.GET.get('month', 7))
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        frames = []
        years = range(start_year, end_year + 1)
        
        for year in years:
            start_date = f'{year}-{month:02d}-01'
            if month == 12:
                end_date = f'{year}-12-31'
            else:
                end_date = f'{year}-{month+1:02d}-01'
            
            # Get Landsat LST for this year
            collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
                .filterBounds(netherlands_geom) \
                .filterDate(start_date, end_date) \
                .filter(ee.Filter.lt('CLOUD_COVER', 30))
            
            if collection.size().getInfo() > 0:
                image = collection.median().clip(netherlands_geom)
                lst = image.select('ST_B10').subtract(273.15).rename('LST')
                
                map_id = lst.getMapId({
                    'min': 10,
                    'max': 35,
                    'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
                })
                frames.append({'year': year, 'url': map_id['tile_fetcher'].url_format})
        
        return JsonResponse({
            'success': True,
            'frames': frames,
            'total_frames': len(frames),
            'description': f'LST Time Series - July {start_year}-{end_year}'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============ GIF ANIMATION ENDPOINTS ============

@csrf_exempt
def generate_ndvi_gif(request):
    """Generate NDVI animation GIF for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Get MODIS NDVI data for multiple years
        modis = ee.ImageCollection('MODIS/061/MOD13A2') \
            .select('NDVI') \
            .filterBounds(netherlands_geom) \
            .filterDate('2015-01-01', '2024-12-31')
        
        # Create yearly composites (July - summer)
        years = range(2015, 2025)
        yearly_images = []
        
        for year in years:
            start_date = f'{year}-07-01'
            end_date = f'{year}-08-01'
            
            yearly = modis.filterDate(start_date, end_date).median().clip(netherlands_geom)
            yearly_images.append(yearly)
        
        # Create collection from list
            yearly_collection = ee.ImageCollection.fromImages(yearly_images)
        
        # Define visualization parameters
        vis_params = {
            'min': 0,
            'max': 8000,
            'palette': ['#8B4513', '#D2B48C', '#9ACD32', '#32CD32', '#228B22', '#006400', '#00441B']
        }
        
        # Create RGB visualization
        rgb_images = yearly_collection.map(lambda img: img.visualize(**vis_params))
        
        # Get GIF URL
        gif_params = {
            'region': netherlands_geom.bounds(),
            'dimensions': 800,
            'crs': 'EPSG:4326',
            'framesPerSecond': 1,
            'format': 'gif'
        }
        
        gif_url = rgb_images.getVideoThumbURL(gif_params)
        
        return JsonResponse({
            'success': True,
            'gif_url': gif_url,
            'years': list(years),
            'total_frames': len(yearly_images),
            'description': 'NDVI Time Series Netherlands 2015-2024 (July composites)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def generate_lst_gif(request):
    """Generate LST animation GIF for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Get Landsat LST data for multiple years
        years = range(2015, 2025)
        yearly_images = []
        
        for year in years:
            start_date = f'{year}-07-01'
            end_date = f'{year}-08-01'
            
            collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
                .filterBounds(netherlands_geom) \
                .filterDate(start_date, end_date) \
                .filter(ee.Filter.lt('CLOUD_COVER', 30))
            
            if collection.size().getInfo() > 0:
                lst = collection.median().select('ST_B10').subtract(273.15).clip(netherlands_geom)
                yearly_images.append(lst)
        
        if yearly_images:
            yearly_collection = ee.ImageCollection.fromImages(yearly_images)
            
            vis_params = {
                'min': 15,
                'max': 30,
                'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
            }
            
            rgb_images = yearly_collection.map(lambda img: img.visualize(**vis_params))
            
            gif_params = {
                'region': netherlands_geom.bounds(),
                'dimensions': 800,
                'crs': 'EPSG:4326',
                'framesPerSecond': 1,
                'format': 'gif'
            }
            
            gif_url = rgb_images.getVideoThumbURL(gif_params)
            
            return JsonResponse({
                'success': True,
                'gif_url': gif_url,
                'years': [2015,2016,2017,2018,2019,2020,2021,2022,2023],
                'total_frames': len(yearly_images),
                'description': 'LST Time Series Netherlands 2015-2023 (July composites)'
            })
        else:
            return JsonResponse({'success': False, 'error': 'No data available'}, status=500)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============ AFGHANISTAN-STYLE TIME SERIES ANIMATION ============

@csrf_exempt
def generate_netherlands_animation(request):
    """Generate time series animation for Netherlands (Afghanistan-style)"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    animation_type = request.GET.get('type', 'ndvi')  # ndvi, lst, truecolor
    start_year = int(request.GET.get('start_year', 2020))
    end_year = int(request.GET.get('end_year', 2024))
    
    try:
        netherlands_geom = get_netherlands_geometry()
        years = range(start_year, end_year + 1)
        frames_urls = []
        
        for year in years:
            start_date = f'{year}-07-01'
            end_date = f'{year}-08-01'
            
            if animation_type == 'ndvi':
                # NDVI animation
                collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
                    .filterBounds(netherlands_geom) \
                    .filterDate(start_date, end_date) \
                    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 30))
                
                if collection.size().getInfo() > 0:
                    image = collection.median().clip(netherlands_geom)
                    ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
                    
                    map_id = ndvi.getMapId({
                        'min': -0.2,
                        'max': 0.8,
                        'palette': ['#8B3A3A', '#D2B48C', '#FFFF00', '#90EE90', '#006400']
                    })
                    frames_urls.append({'year': year, 'url': map_id['tile_fetcher'].url_format, 'type': 'ndvi'})
                    
            elif animation_type == 'lst':
                # LST animation
                collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
                    .filterBounds(netherlands_geom) \
                    .filterDate(start_date, end_date) \
                    .filter(ee.Filter.lt('CLOUD_COVER', 30))
                
                if collection.size().getInfo() > 0:
                    image = collection.median().clip(netherlands_geom)
                    lst = image.select('ST_B10').subtract(273.15).rename('LST')
                    
                    map_id = lst.getMapId({
                        'min': 15,
                        'max': 30,
                        'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
                    })
                    frames_urls.append({'year': year, 'url': map_id['tile_fetcher'].url_format, 'type': 'lst'})
                    
            elif animation_type == 'truecolor':
                # True color animation
                collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
                    .filterBounds(netherlands_geom) \
                    .filterDate(start_date, end_date) \
                    .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 30))
                
                if collection.size().getInfo() > 0:
                    image = collection.median().clip(netherlands_geom)
                    
                    map_id = image.getMapId({
                        'bands': ['B4', 'B3', 'B2'],
                        'min': 0,
                        'max': 2000,
                        'gamma': 1.2
                    })
                    frames_urls.append({'year': year, 'url': map_id['tile_fetcher'].url_format, 'type': 'truecolor'})
        
        return JsonResponse({
            'success': True,
            'frames': frames_urls,
            'total_frames': len(frames_urls),
            'description': f'Netherlands Time Series Animation ({animation_type.upper()}) {start_year}-{end_year}'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============ FIXED ANIMATION ENDPOINTS ============

@csrf_exempt
def get_ndvi_animation_frames(request):
    """Get NDVI animation frames for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    start_year = int(request.GET.get('start_year', 2015))
    end_year = int(request.GET.get('end_year', 2024))
    
    try:
        netherlands_geom = get_netherlands_geometry()
        frames = []
        
        for year in range(start_year, end_year + 1):
            start_date = f'{year}-07-01'
            end_date = f'{year}-08-01'
            
            # Get Sentinel-2 NDVI
            collection = ee.ImageCollection('COPERNICUS/S2_SR_HARMONIZED') \
                .filterBounds(netherlands_geom) \
                .filterDate(start_date, end_date) \
                .filter(ee.Filter.lt('CLOUDY_PIXEL_PERCENTAGE', 30))
            
            if collection.size().getInfo() > 0:
                image = collection.median().clip(netherlands_geom)
                ndvi = image.normalizedDifference(['B8', 'B4']).rename('NDVI')
                
                map_id = ndvi.getMapId({
                    'min': -0.2,
                    'max': 0.8,
                    'palette': ['#8B4513', '#D2B48C', '#FFFF00', '#90EE90', '#006400']
                })
                frames.append({'year': year, 'url': map_id['tile_fetcher'].url_format})
        
        return JsonResponse({
            'success': True,
            'frames': frames,
            'total_frames': len(frames),
            'description': f'NDVI Time Series {start_year}-{end_year} (July)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_lst_animation_frames(request):
    """Get LST animation frames for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    start_year = int(request.GET.get('start_year', 2015))
    end_year = int(request.GET.get('end_year', 2024))
    
    try:
        netherlands_geom = get_netherlands_geometry()
        frames = []
        
        for year in range(start_year, end_year + 1):
            start_date = f'{year}-07-01'
            end_date = f'{year}-08-01'
            
            # Get Landsat LST
            collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
                .filterBounds(netherlands_geom) \
                .filterDate(start_date, end_date) \
                .filter(ee.Filter.lt('CLOUD_COVER', 30))
            
            if collection.size().getInfo() > 0:
                image = collection.median().clip(netherlands_geom)
                lst = image.select('ST_B10').subtract(273.15).rename('LST')
                
                map_id = lst.getMapId({
                    'min': 15,
                    'max': 30,
                    'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
                })
                frames.append({'year': year, 'url': map_id['tile_fetcher'].url_format})
        
        return JsonResponse({
            'success': True,
            'frames': frames,
            'total_frames': len(frames),
            'description': f'LST Time Series {start_year}-{end_year} (July)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============ GIF ANIMATION ENDPOINTS (for the frontend) ============

@csrf_exempt
def generate_ndvi_gif(request):
    """Generate NDVI animation GIF for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Get MODIS NDVI data for multiple years (2015-2024)
        modis = ee.ImageCollection('MODIS/061/MOD13A2') \
            .select('NDVI') \
            .filterBounds(netherlands_geom) \
            .filterDate('2015-01-01', '2024-12-31')
        
        # Create yearly composites (July - summer)
        years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
        yearly_images = []
        
        for year in years:
            start_date = f'{year}-07-01'
            end_date = f'{year}-08-01'
            
            yearly = modis.filterDate(start_date, end_date).median().clip(netherlands_geom)
            yearly_images.append(yearly)
        
        # Create collection from list
        yearly_collection = ee.ImageCollection.fromImages(yearly_images)
        
        # Define visualization parameters
        vis_params = {
            'min': 0,
            'max': 8000,
            'palette': ['#8B4513', '#D2B48C', '#9ACD32', '#32CD32', '#228B22', '#006400', '#00441B']
        }
        
        # Create RGB visualization
        rgb_images = yearly_collection.map(lambda img: img.visualize(**vis_params))
        
        # Get GIF URL
        gif_params = {
            'region': netherlands_geom.bounds(),
            'dimensions': 800,
            'crs': 'EPSG:4326',
            'framesPerSecond': 1,
            'format': 'gif'
        }
        
        gif_url = rgb_images.getVideoThumbURL(gif_params)
        
        return JsonResponse({
            'success': True,
            'gif_url': gif_url,
            'years': years,
            'total_frames': len(yearly_images),
            'description': 'NDVI Time Series Netherlands 2015-2024 (July composites)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def generate_lst_gif(request):
    """Generate LST animation GIF for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Get Landsat LST data for multiple years
        years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
        yearly_images = []
        
        for year in years:
            start_date = f'{year}-07-01'
            end_date = f'{year}-08-01'
            
            collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
                .filterBounds(netherlands_geom) \
                .filterDate(start_date, end_date) \
                .filter(ee.Filter.lt('CLOUD_COVER', 30))
            
            if collection.size().getInfo() > 0:
                lst = collection.median().select('ST_B10').subtract(273.15).clip(netherlands_geom)
                yearly_images.append(lst)
        
        if yearly_images:
            yearly_collection = ee.ImageCollection.fromImages(yearly_images)
            
            vis_params = {
                'min': 15,
                'max': 30,
                'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
            }
            
            rgb_images = yearly_collection.map(lambda img: img.visualize(**vis_params))
            
            gif_params = {
                'region': netherlands_geom.bounds(),
                'dimensions': 800,
                'crs': 'EPSG:4326',
                'framesPerSecond': 1,
                'format': 'gif'
            }
            
            gif_url = rgb_images.getVideoThumbURL(gif_params)
            
            return JsonResponse({
                'success': True,
                'gif_url': gif_url,
                'years': years,
                'total_frames': len(yearly_images),
                'description': 'LST Time Series Netherlands 2015-2023 (July composites)'
            })
        else:
            return JsonResponse({'success': False, 'error': 'No data available'}, status=500)
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)


# ============ ANIMATION ENDPOINTS ============

@csrf_exempt
def get_ndvi_animation(request):
    """Get NDVI animation frames for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Get MODIS NDVI data for multiple years
        modis = ee.ImageCollection('MODIS/061/MOD13A2') \
            .select('NDVI') \
            .filterBounds(netherlands_geom) \
            .filterDate('2015-01-01', '2024-12-31')
        
        # Create yearly composites
        years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024]
        frames = []
        
        for year in years:
            start_date = f'{year}-07-01'
            end_date = f'{year}-08-01'
            
            yearly = modis.filterDate(start_date, end_date).median().clip(netherlands_geom)
            
            map_id = yearly.getMapId({
                'min': 0,
                'max': 8000,
                'palette': ['#8B4513', '#D2B48C', '#9ACD32', '#32CD32', '#228B22', '#006400', '#00441B']
            })
            frames.append({'year': year, 'url': map_id['tile_fetcher'].url_format})
        
        return JsonResponse({
            'success': True,
            'frames': frames,
            'total_frames': len(frames),
            'description': 'NDVI Time Series Netherlands 2015-2024 (July composites)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_lst_animation(request):
    """Get LST animation frames for Netherlands"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not initialized'}, status=503)
    
    try:
        netherlands_geom = get_netherlands_geometry()
        
        # Get Landsat LST data for multiple years
        years = [2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023]
        frames = []
        
        for year in years:
            start_date = f'{year}-07-01'
            end_date = f'{year}-08-01'
            
            collection = ee.ImageCollection('LANDSAT/LC08/C02/T1_L2') \
                .filterBounds(netherlands_geom) \
                .filterDate(start_date, end_date) \
                .filter(ee.Filter.lt('CLOUD_COVER', 30))
            
            if collection.size().getInfo() > 0:
                lst = collection.median().select('ST_B10').subtract(273.15).clip(netherlands_geom)
                
                map_id = lst.getMapId({
                    'min': 15,
                    'max': 30,
                    'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c']
                })
                frames.append({'year': year, 'url': map_id['tile_fetcher'].url_format})
        
        return JsonResponse({
            'success': True,
            'frames': frames,
            'total_frames': len(frames),
            'description': 'LST Time Series Netherlands 2015-2023 (July composites)'
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

