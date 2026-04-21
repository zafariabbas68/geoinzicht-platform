import ee

def add_layer_endpoints():
    """Generate all new layer endpoint functions"""
    
    endpoints = {
        # Climate & Weather
        'precipitation': {
            'dataset': 'ECMWF/ERA5_LAND/DAILY_AGGR',
            'band': 'total_precipitation_sum',
            'min': 0, 'max': 1000,
            'palette': ['#ffffff', '#c7e9b4', '#7fcdbb', '#41b6c4', '#1d91c0', '#225ea8', '#0c2c84'],
            'desc': 'Total Annual Precipitation (mm) - 2023'
        },
        'temperature-anomaly': {
            'dataset': 'ECMWF/ERA5_LAND/DAILY_AGGR',
            'band': 'temperature_2m',
            'min': -5, 'max': 5,
            'palette': ['#d73027', '#fc8d59', '#fee090', '#ffffbf', '#e0f3f8', '#abd9e9', '#74add1'],
            'desc': 'Temperature Anomaly (°C)'
        },
        'solar-radiation': {
            'dataset': 'ECMWF/ERA5_LAND/DAILY_AGGR',
            'band': 'surface_solar_radiation_downwards',
            'min': 0, 'max': 6000,
            'palette': ['#313695', '#4575b4', '#74add1', '#abd9e9', '#e0f3f8', '#ffffbf', '#fee090', '#fdae61', '#f46d43', '#d73027'],
            'desc': 'Solar Radiation (Wh/m²)'
        },
        
        # Water Resources
        'flood-hazard': {
            'dataset': 'JRC/GSW1_4/GlobalSurfaceWater',
            'band': 'max_extent',
            'min': 0, 'max': 100,
            'palette': ['#ffffff', '#0000ff'],
            'desc': 'Flood Hazard Zones'
        },
        'water-quality': {
            'dataset': 'COPERNICUS/S2_SR_HARMONIZED',
            'band': 'B4/B3',
            'min': 0.5, 'max': 2.0,
            'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c'],
            'desc': 'Water Turbidity Index'
        },
        
        # Air Quality
        'no2': {
            'dataset': 'COPERNICUS/S5P/OFFL/L3_NO2',
            'band': 'NO2_column_number_density',
            'min': 0, 'max': 0.0002,
            'palette': ['#2c7bb6', '#abd9e9', '#ffffbf', '#fdae61', '#d7191c'],
            'desc': 'NO₂ Concentration (mol/m²)'
        },
        'pm25': {
            'dataset': 'NASA/GSFC/GLDAS/NOAH',
            'band': 'Rainf_f_tavg',
            'min': 0, 'max': 50,
            'palette': ['#ffffcc', '#a1dab4', '#41b6c4', '#2c7fb8', '#253494'],
            'desc': 'PM2.5 Estimate'
        },
        
        # Vegetation
        'evi': {
            'dataset': 'MODIS/061/MOD13A2',
            'band': 'EVI',
            'min': 0, 'max': 10000,
            'palette': ['#d73027', '#f46d43', '#fdae61', '#fee08b', '#d9ef8b', '#a6d96a', '#66bd63', '#1a9850'],
            'desc': 'Enhanced Vegetation Index'
        },
        'gpp': {
            'dataset': 'MODIS/006/MOD17A2H',
            'band': 'Gpp',
            'min': 0, 'max': 1000,
            'palette': ['#ffffcc', '#c7e9b4', '#7fcdbb', '#41b6c4', '#1d91c0', '#225ea8', '#0c2c84'],
            'desc': 'Gross Primary Productivity (kg C/m²)'
        },
        
        # Agriculture
        'soil-moisture': {
            'dataset': 'NASA/USDA/FSL/SMAP',
            'band': 'ssm',
            'min': 0, 'max': 0.5,
            'palette': ['#8c510a', '#d8b365', '#f6e8c3', '#c7eae5', '#5ab4ac', '#01665e'],
            'desc': 'Soil Moisture (m³/m³)'
        },
        'crop-health': {
            'dataset': 'COPERNICUS/S2_SR_HARMONIZED',
            'band': 'NDVI',
            'min': -0.2, 'max': 0.9,
            'palette': ['#8B3A3A', '#D2B48C', '#FFFF00', '#90EE90', '#006400'],
            'desc': 'Crop Health Index'
        }
    }
    
    print("✅ Layer endpoints defined")
    return endpoints

if __name__ == "__main__":
    add_layer_endpoints()
