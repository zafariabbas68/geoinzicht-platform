from django.urls import path
from . import views

urlpatterns = [
    path('proxy/wms/', views.proxy_wms_request, name='proxy-wms'),
    path('pdok/datasets/', views.pdok_datasets, name='pdok-datasets'),
]
