from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views.pdok_integration import PDOKDatasetsView, PDOKWMSProxyView, SpatialSearchView

router = DefaultRouter()

urlpatterns = [
    # PDOK Integration
    path('pdok/datasets/', PDOKDatasetsView.as_view(), name='pdok-datasets'),
    path('pdok/wms/proxy/', PDOKWMSProxyView.as_view(), name='pdok-wms-proxy'),
    path('search/spatial/', SpatialSearchView.as_view(), name='spatial-search'),
    
    # Include router URLs
    path('', include(router.urls)),
]
