from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('proxy/wms/', views.proxy_wms_request, name='proxy-wms'),
    path('pdok/datasets/', views.pdok_datasets, name='pdok-datasets'),
    
    # Core GEE Endpoints
    path('gee/lst/', views.get_lst_data, name='gee-lst'),
    path('gee/lulc/', views.get_lulc_data, name='gee-lulc'),
    path('gee/ndvi/', views.get_ndvi_data, name='gee-ndvi'),
    path('gee/elevation/', views.get_elevation_data, name='gee-elevation'),
    path('gee/dtm/', views.get_dtm_data, name='gee-dtm'),
    path('gee/slope/', views.get_slope_data, name='gee-slope'),
    path('gee/aspect/', views.get_aspect_data, name='gee-aspect'),
    path('gee/hillshade/', views.get_hillshade_data, name='gee-hillshade'),
    path('gee/water/', views.get_water_bodies_data, name='gee-water'),
    path('gee/treecover/', views.get_tree_cover_data, name='gee-treecover'),
    path('gee/ndwi/', views.get_ndwi_data, name='gee-ndwi'),
    path('gee/ndbi/', views.get_ndbi_data, name='gee-ndbi'),
    path('gee/wind/', views.get_wind_speed_data, name='gee-wind'),
    path('gee/wetlands/', views.get_wetlands_data, name='gee-wetlands'),
    path('gee/coastline/', views.get_coastline_data, name='gee-coastline'),
    path('gee/maxspeed/', views.get_max_speed_data, name='gee-maxspeed'),
    path('gee/boundary/', views.get_global_boundary_data, name='gee-boundary'),
    
    # Nighttime & Urban Analytics
    path('gee/nightlights/', views.get_nighttime_lights_data, name='gee-nightlights'),
    path('gee/urban-heat-island/', views.get_urban_heat_island_data, name='gee-urban-heat-island'),
    path('gee/light-pollution/', views.get_light_pollution_data, name='gee-light-pollution'),
    path('gee/population-density/', views.get_population_density_data, name='gee-population-density'),
    
    # ============ TRANSPORTATION NETWORKS ============
    path('gee/roads/', views.get_road_network_data, name='gee-roads'),
    path('gee/railways/', views.get_railway_network_data, name='gee-railways'),
    path('gee/metro/', views.get_metro_network_data, name='gee-metro'),
    path('gee/tram/', views.get_tram_network_data, name='gee-tram'),
    path('gee/bus/', views.get_bus_network_data, name='gee-bus'),
    path('gee/cycling/', views.get_cycling_network_data, name='gee-cycling'),
    path('gee/transport-hubs/', views.get_transport_hubs_data, name='gee-transport-hubs'),
    
    # Advanced EO Analytics
    path('gee/urban-growth/', views.get_urban_growth_data, name='gee-urban-growth'),
    path('gee/building-footprints/', views.get_building_footprints_data, name='gee-building-footprints'),
    path('gee/ndvi-animation/', views.get_ndvi_animation_data, name='gee-ndvi-animation'),
    path('gee/landcover-change/', views.get_landcover_change_data, name='gee-landcover-change'),
    path('gee/agriculture-health/', views.get_agriculture_health_data, name='gee-agriculture-health'),
    path('gee/flood-risk/', views.get_flood_risk_data, name='gee-flood-risk'),
    path('gee/carbon-storage/', views.get_carbon_storage_data, name='gee-carbon-storage'),
    path('gee/solar-potential/', views.get_solar_potential_data, name='gee-solar-potential'),
    path('gee/air-quality/', views.get_air_quality_data, name='gee-air-quality'),
    path('gee/water-quality/', views.get_water_quality_data, name='gee-water-quality'),
    path('gee/biodiversity/', views.get_biodiversity_index_data, name='gee-biodiversity'),
    path('gee/drought-index/', views.get_drought_index_data, name='gee-drought-index'),
    
    # Environmental
    path('gee/aerosol/', views.get_aerosol_data, name='gee-aerosol'),
    path('gee/albedo/', views.get_surface_albedo_data, name='gee-albedo'),
    path('gee/evapotranspiration/', views.get_evapotranspiration_data, name='gee-evapotranspiration'),
    path('gee/lst-trend/', views.get_land_surface_temperature_trend, name='gee-lst-trend'),
    path('gee/ndvi_anim/', views.get_ndvi_animation, name='gee-ndvi-animation'),
    path('gee/lst_anim/', views.get_lst_animation, name='gee-lst-animation'),
    path('gee/ndvi-animation-frames/', views.get_ndvi_animation_frames, name='gee-ndvi-animation-frames'),
    path('gee/lst-animation-frames/', views.get_lst_animation_frames, name='gee-lst-animation-frames'),
    path('gee/ndvi-gif/', views.generate_ndvi_gif, name='gee-ndvi-gif'),
    path('gee/lst-gif/', views.generate_lst_gif, name='gee-lst-gif'),
    path('gee/netherlands-animation/', views.generate_netherlands_animation, name='gee-netherlands-animation'),
    path('gee/ndvi-animation-frames/', views.get_ndvi_animation_frames, name='gee-ndvi-animation-frames'),
    path('gee/lst-animation-frames/', views.get_lst_animation_frames, name='gee-lst-animation-frames'),
    path('gee/climate-trend/', views.get_climate_trend_data, name='gee-climate-trend'),
]
