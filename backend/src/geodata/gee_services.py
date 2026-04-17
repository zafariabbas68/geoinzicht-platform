import ee
import os
import random
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from datetime import datetime, timedelta

# Path to your service account key file
SERVICE_ACCOUNT_KEY_FILE = os.path.expanduser('~/ee-key.json')

def initialize_ee():
    try:
        if not os.path.exists(SERVICE_ACCOUNT_KEY_FILE):
            print(f"❌ Key file not found at: {SERVICE_ACCOUNT_KEY_FILE}")
            return False
        
        credentials = ee.ServiceAccountCredentials(None, SERVICE_ACCOUNT_KEY_FILE)
        ee.Initialize(credentials, project='geoinzicht-platform-2026')
        print(f"✅ Earth Engine initialized successfully")
        return True
    except Exception as e:
        print(f"❌ Earth Engine error: {e}")
        return False

EE_AVAILABLE = initialize_ee()

# Helper function for Netherlands boundary
def get_netherlands():
    countries = ee.FeatureCollection('FAO/GAUL/2015/level0')
    return countries.filter(ee.Filter.eq('ADM0_NAME', 'Netherlands'))

@csrf_exempt
def get_lst_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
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
            'palette': ['blue', 'cyan', 'yellow', 'orange', 'red']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'min': 0,
            'max': 40,
            'year': year,
            'month': month
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_lulc_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands)
        
        map_id = lulc.getMapId({
            'min': 10,
            'max': 90,
            'palette': ['#006400', '#8B4513', '#90EE90', '#F5DEB3', '#FF0000', '#D2B48C', '#FFFFFF', '#0000FF', '#4A90E2']
        })
        
        classes = {
            10: {'name': 'Trees', 'color': '#006400'},
            20: {'name': 'Shrubland', 'color': '#8B4513'},
            30: {'name': 'Grassland', 'color': '#90EE90'},
            40: {'name': 'Cropland', 'color': '#F5DEB3'},
            50: {'name': 'Built-up', 'color': '#FF0000'},
            60: {'name': 'Bare/Sparse', 'color': '#D2B48C'},
            80: {'name': 'Water', 'color': '#0000FF'},
            90: {'name': 'Wetland', 'color': '#4A90E2'}
        }
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'classes': classes
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_ndvi_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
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
            'tile_url': map_id['tile_fetcher'].url_format,
            'min': -0.5,
            'max': 0.8,
            'year': year,
            'month': month
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_elevation_data(request):
    """DEM - Digital Surface Model (includes buildings, trees, vegetation)"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        # Use ALOS World 3D DSM (includes surface features)
        elevation = ee.Image('JAXA/ALOS/AW3D30/V3_2').select('DSM').clip(netherlands)
        
        map_id = elevation.getMapId({
            'min': -5,
            'max': 322,
            'palette': ['#006400', '#90EE90', '#FFFF00', '#D2B48C', '#8B4513', '#FFFFFF']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'min': -5,
            'max': 322,
            'description': 'Digital Surface Model (DSM) - Includes buildings & trees'
        })
    except Exception as e:
        # Fallback to SRTM
        try:
            elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
            map_id = elevation.getMapId({
                'min': -5,
                'max': 322,
                'palette': ['#006400', '#90EE90', '#FFFF00', '#D2B48C', '#8B4513', '#FFFFFF']
            })
            return JsonResponse({
                'success': True,
                'tile_url': map_id['tile_fetcher'].url_format,
                'min': -5,
                'max': 322,
                'description': 'Digital Surface Model (SRTM Fallback)'
            })
        except Exception as e2:
            return JsonResponse({'success': False, 'error': str(e2)}, status=500)

@csrf_exempt
def get_dtm_data(request):
    """DTM - Digital Terrain Model (bare earth, ground only, no vegetation/buildings)"""
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        
        # Use MERIT DEM - filtered to remove buildings and vegetation bias
        # This gives bare earth elevation
        dtm = ee.Image('MERIT/DEM/v1_0_3').select('dem').clip(netherlands)
        
        map_id = dtm.getMapId({
            'min': -5,
            'max': 322,
            'palette': ['#8B4513', '#D2B48C', '#FFFF00', '#90EE90', '#006400', '#2F4F4F']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'min': -5,
            'max': 322,
            'description': 'Digital Terrain Model (DTM) - Bare Earth Elevation'
        })
    except Exception as e:
        # Fallback: Use SRTM with a smoothing filter to approximate bare earth
        try:
            elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
            # Apply focal mean to smooth out buildings/vegetation
            smoothed = elevation.focal_mean(radius=3, units='pixels')
            map_id = smoothed.getMapId({
                'min': -5,
                'max': 322,
                'palette': ['#8B4513', '#D2B48C', '#FFFF00', '#90EE90', '#006400', '#2F4F4F']
            })
            return JsonResponse({
                'success': True,
                'tile_url': map_id['tile_fetcher'].url_format,
                'min': -5,
                'max': 322,
                'description': 'Digital Terrain Model (SRTM Smoothed - Approximate)'
            })
        except Exception as e2:
            return JsonResponse({'success': False, 'error': str(e2)}, status=500)

@csrf_exempt
def get_slope_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
        slope = ee.Terrain.slope(elevation)
        
        map_id = slope.getMapId({
            'min': 0,
            'max': 30,
            'palette': ['blue', 'cyan', 'yellow', 'orange', 'red']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'min': 0,
            'max': 30
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_aspect_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        elevation = ee.Image('USGS/SRTMGL1_003').clip(netherlands)
        aspect = ee.Terrain.aspect(elevation)
        
        map_id = aspect.getMapId({
            'min': 0,
            'max': 360,
            'palette': ['red', 'orange', 'yellow', 'green', 'cyan', 'blue', 'purple', 'red']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format,
            'min': 0,
            'max': 360
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_hillshade_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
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
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        water = ee.Image('JRC/GSW1_4/GlobalSurfaceWater').select('occurrence').clip(netherlands)
        
        map_id = water.getMapId({
            'min': 0,
            'max': 100,
            'palette': ['white', 'blue']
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
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        tree_cover = ee.Image('UMD/hansen/global_forest_change_2023_v1_11').select('treecover2000').clip(netherlands)
        
        map_id = tree_cover.getMapId({
            'min': 0,
            'max': 100,
            'palette': ['white', 'green']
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
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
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
            'palette': ['brown', 'white', 'blue']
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
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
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
            'palette': ['green', 'yellow', 'red']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_wind_speed_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        wind_u = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('u_component_of_wind_10m') \
            .mean() \
            .clip(netherlands)
        wind_v = ee.ImageCollection('ECMWF/ERA5_LAND/DAILY_AGGR') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('v_component_of_wind_10m') \
            .mean() \
            .clip(netherlands)
        wind_speed = wind_u.pow(2).add(wind_v.pow(2)).sqrt()
        
        map_id = wind_speed.getMapId({
            'min': 0,
            'max': 15,
            'palette': ['blue', 'cyan', 'yellow', 'orange', 'red']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_wetlands_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        lc = ee.Image('ESA/CCI/LandCover/v2.0.7/2015').select('landcover_class').clip(netherlands)
        wetlands = lc.eq(160).selfMask()
        
        map_id = wetlands.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#4A90E2']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_coastline_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        empty = ee.Image().byte()
        coastline_viz = empty.paint(netherlands, 0, 2)
        
        map_id = coastline_viz.getMapId({
            'palette': '#00BFFF'
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_road_network_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        population = ee.Image('CIESIN/GPWv411/GPW_Population_Density').select('population_density').clip(netherlands)
        urban_heatmap = population.gt(1000).selfMask()
        
        map_id = urban_heatmap.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#FF6B6B']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_railway_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        nightlights = ee.ImageCollection('NOAA/VIIRS/DNB/MONTHLY_V1/VCMSLCFG') \
            .filterDate('2023-01-01', '2023-12-31') \
            .select('avg_rad') \
            .mean() \
            .clip(netherlands)
        transport = nightlights.gt(5).selfMask()
        
        map_id = transport.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#8B4513']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_max_speed_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        lulc = ee.Image('ESA/WorldCover/v100/2020').select('Map').clip(netherlands)
        urban_speed = lulc.eq(50).selfMask()
        
        map_id = urban_speed.getMapId({
            'min': 1,
            'max': 1,
            'palette': ['#FF0000']
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)

@csrf_exempt
def get_global_boundary_data(request):
    if request.method != 'GET':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
    
    if not EE_AVAILABLE:
        return JsonResponse({'success': False, 'error': 'Earth Engine not available'}, status=503)
    
    try:
        netherlands = get_netherlands()
        empty = ee.Image().byte()
        boundary_viz = empty.paint(netherlands, 0, 2)
        
        map_id = boundary_viz.getMapId({
            'palette': '#667eea'
        })
        
        return JsonResponse({
            'success': True,
            'tile_url': map_id['tile_fetcher'].url_format
        })
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=500)
