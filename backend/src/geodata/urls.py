from django.urls import path
from . import views
from . import gee_services

urlpatterns = [
    path('proxy/wms/', views.proxy_wms_request, name='proxy-wms'),
    path('pdok/datasets/', views.pdok_datasets, name='pdok-datasets'),
    # GEE Endpoints
    path('gee/lst/', gee_services.get_lst_data, name='gee-lst'),
    path('gee/lulc/', gee_services.get_lulc_data, name='gee-lulc'),
    path('gee/ndvi/', gee_services.get_ndvi_data, name='gee-ndvi'),
    path('gee/elevation/', gee_services.get_elevation_data, name='gee-elevation'),
    path('gee/dtm/', gee_services.get_dtm_data, name='gee-dtm'),
    path('gee/slope/', gee_services.get_slope_data, name='gee-slope'),
    path('gee/aspect/', gee_services.get_aspect_data, name='gee-aspect'),
    path('gee/hillshade/', gee_services.get_hillshade_data, name='gee-hillshade'),
    path('gee/water/', gee_services.get_water_bodies_data, name='gee-water'),
    path('gee/treecover/', gee_services.get_tree_cover_data, name='gee-treecover'),
    path('gee/ndwi/', gee_services.get_ndwi_data, name='gee-ndwi'),
    path('gee/ndbi/', gee_services.get_ndbi_data, name='gee-ndbi'),
    path('gee/wind/', gee_services.get_wind_speed_data, name='gee-wind'),
    path('gee/wetlands/', gee_services.get_wetlands_data, name='gee-wetlands'),
    path('gee/coastline/', gee_services.get_coastline_data, name='gee-coastline'),
    path('gee/roads/', gee_services.get_road_network_data, name='gee-roads'),
    path('gee/railways/', gee_services.get_railway_data, name='gee-railways'),
    path('gee/maxspeed/', gee_services.get_max_speed_data, name='gee-maxspeed'),
    path('gee/boundary/', gee_services.get_global_boundary_data, name='gee-boundary'),
]
