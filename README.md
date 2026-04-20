
# 🌍 GeoInzicht Platform

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://python.org)
[![Django](https://img.shields.io/badge/Django-5.0.6-green.svg)](https://djangoproject.com)
[![Earth Engine](https://img.shields.io/badge/Google-Earth%20Engine-orange.svg)](https://earthengine.google.com)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![OpenLayers](https://img.shields.io/badge/OpenLayers-9.2.4-blue.svg)](https://openlayers.org)

**Professional Geospatial Intelligence Platform** with Google Earth Engine integration, real-time IoT streaming, INSPIRE compliance, and advanced GIS analytics.

## 📸 Screenshots

| Main Dashboard | GEE Analytics |
|----------------|---------------|
| ![Dashboard](https://via.placeholder.com/400x200?text=Main+Dashboard) | ![GEE](https://via.placeholder.com/400x200?text=GEE+Analytics) |

## ✨ Features

### 🛰️ Google Earth Engine Integration
- **Land Surface Temperature (LST)** - Thermal mapping from Landsat 8
- **Land Use/Land Cover (LULC)** - ESA WorldCover 10m classification
- **NDVI (Vegetation Health)** - Sentinel-2 based vegetation index
- **Digital Elevation Model (DEM)** - SRTM 90m terrain data
- **Slope & Aspect Analysis** - Terrain steepness and direction
- **Hillshade Relief** - 3D terrain visualization
- **Water Bodies Detection** - JRC Global Surface Water
- **Tree Cover Density** - Hansen Global Forest Change
- **NDWI (Water Index)** - Water body detection
- **NDBI (Built-up Index)** - Urban area detection

### 📡 Real-time IoT Streaming
- **Temperature** - Live ambient temperature monitoring
- **Humidity** - Real-time humidity levels
- **Air Quality Index (AQI)** - Air quality monitoring
- **Atmospheric Pressure** - Barometric pressure
- **UV Index** - Ultraviolet radiation
- **Precipitation** - Rainfall detection
- **Live Charts** - Real-time data visualization

### 🗺️ Infrastructure & Transport
- **Road Network** - Major roads and highways
- **Railway & Metro** - Train and subway systems
- **Maximum Speed Limits** - Speed zone mapping
- **Urban Density** - Population-based density mapping

### 🇳🇱 Dutch Geo-standards
- **INSPIRE Compliant** - EU spatial data infrastructure
- **BAG Proxy** - Building footprints
- **AHN-like DEM** - Elevation modeling
- **TOP10NL Integration** - Topographic mapping

### 📊 Advanced Analytics
- **Change Detection** - Compare NDVI/LST between years
- **Time Series Analysis** - Historical data trends
- **Zonal Statistics** - Per-municipality analysis
- **Climate Trends** - 1900-2100 projections
- **Land Cover Distribution** - Pie chart visualization

### 💾 Export Capabilities
- **PNG Export** - Save map as image
- **CSV Export** - Layer data export
- **Coordinate Copy** - Click to copy coordinates

## 🚀 Quick Start

### Prerequisites

- Python 3.13+
- Google Earth Engine account ([Register here](https://code.earthengine.google.com/register))
- Git

### Installation

```bash
# Clone repository
git clone https://github.com/zafariabbas68/geoinzicht-platform.git
cd geoinzicht-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set up Earth Engine authentication
earthengine authenticate

# Run migrations
cd backend/src
python manage.py migrate

# Start development server
python manage.py runserver
