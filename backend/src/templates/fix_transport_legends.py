import re

with open('index.html', 'r') as f:
    content = f.read()

# Find and replace the showLegend function with improved version
old_pattern = r'function showLegend\(layerName, endpoint\) \{.*?\n        \}'
new_function = '''function showLegend(layerName, endpoint) {
            // Default legend for all layers
            let titleText = layerName;
            let descText = "Professional geospatial layer for the Netherlands using satellite Earth observation data. Click on layer cards to load and visualize different environmental, transportation, and climate datasets.";
            let sourceText = "Earth Engine / Satellite Imagery";
            let colorsHtml = '<div class="legend-colors"><div class="legend-color-item"><div class="legend-color-box" style="background: linear-gradient(90deg, #2c7bb6, #abd9e9, #ffffbf, #fdae61, #d7191c); width: 100%; height: 20px; border-radius: 4px;"></div><span class="legend-color-label">Low → High Intensity</span></div></div>';
            
            // Specific legends for Climate layers
            if (endpoint === 'lst') {
                titleText = "🌡️ Land Surface Temperature";
                descText = "Measures the temperature of the Earth's surface using thermal infrared bands from Landsat 8 satellites. Higher values (red) indicate warmer surfaces like urban areas, while lower values (blue) represent cooler surfaces like water bodies and forests.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #2c7bb6"></div><span class="legend-color-label">Cool: 10-15°C</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #abd9e9"></div><span class="legend-color-label">Mild: 15-20°C</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffffbf"></div><span class="legend-color-label">Moderate: 20-25°C</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #fdae61"></div><span class="legend-color-label">Warm: 25-30°C</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #d7191c"></div><span class="legend-color-label">Hot: 30-35°C</span></div></div>';
                sourceText = "Landsat 8 | 30m resolution | Summer composite";
            } 
            else if (endpoint === 'ndvi') {
                titleText = "🌿 NDVI - Vegetation Health";
                descText = "Normalized Difference Vegetation Index measures vegetation density and health. Higher values (green) indicate healthy, dense vegetation. Lower values (brown) represent bare soil, urban areas, or water.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #8B3A3A"></div><span class="legend-color-label">Barren/Urban</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #D2B48C"></div><span class="legend-color-label">Sparse vegetation</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFFF00"></div><span class="legend-color-label">Moderate vegetation</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #90EE90"></div><span class="legend-color-label">Healthy vegetation</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #006400"></div><span class="legend-color-label">Very healthy vegetation</span></div></div>';
                sourceText = "Sentinel-2 | 10m resolution";
            }
            else if (endpoint === 'lulc') {
                titleText = "🗺️ Land Use/Land Cover";
                descText = "Classification of land surface into different types including forests, grasslands, croplands, built-up areas, and water bodies.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #006400"></div><span class="legend-color-label">Forests</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #8B4513"></div><span class="legend-color-label">Shrubland</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #90EE90"></div><span class="legend-color-label">Grassland</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #F5DEB3"></div><span class="legend-color-label">Cropland</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FF0000"></div><span class="legend-color-label">Built-up</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #0000FF"></div><span class="legend-color-label">Water</span></div></div>';
                sourceText = "ESA WorldCover | 10m resolution | 2020";
            }
            // Terrain layers
            else if (endpoint === 'elevation') {
                titleText = "⛰️ Digital Elevation Model";
                descText = "Shows the elevation of the Earth's surface above sea level. Lower elevations (green) represent lowlands, while higher elevations (brown/white) represent hills and elevated areas.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #006400"></div><span class="legend-color-label">Low: 0-50m</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #90EE90"></div><span class="legend-color-label">50-100m</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFFF00"></div><span class="legend-color-label">100-150m</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #D2B48C"></div><span class="legend-color-label">150-200m</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #8B4513"></div><span class="legend-color-label">200-250m</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFFFFF"></div><span class="legend-color-label">High: 250-322m</span></div></div>';
                sourceText = "SRTM | 30m resolution";
            }
            else if (endpoint === 'slope') {
                titleText = "📐 Slope Map";
                descText = "Shows the steepness of terrain measured in degrees. Important for identifying areas prone to erosion or suitable for construction.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #4575b4"></div><span class="legend-color-label">Flat: 0-5°</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #91bfdb"></div><span class="legend-color-label">Gentle: 5-10°</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffffbf"></div><span class="legend-color-label">Moderate: 10-15°</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #fc8d59"></div><span class="legend-color-label">Steep: 15-20°</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #d73027"></div><span class="legend-color-label">Very Steep: 20-30°</span></div></div>';
                sourceText = "Derived from SRTM DEM";
            }
            else if (endpoint === 'hillshade') {
                titleText = "🌄 Hillshade";
                descText = "Creates a 3D-like visualization of terrain by simulating sunlight and shadows. Helps understand topographic features.";
                colorsHtml = '<div class="legend-colors"><div class="legend-color-item"><div class="legend-color-box" style="background: linear-gradient(90deg, #000000, #FFFFFF); width: 100%; height: 20px; border-radius: 4px;"></div><span class="legend-color-label">Shadow → Light</span></div></div>';
                sourceText = "Derived from SRTM DEM";
            }
            // Nighttime layers
            else if (endpoint === 'nightlights') {
                titleText = "🌙 Nighttime Lights";
                descText = "Shows artificial light intensity at night. Brighter areas (yellow/white) indicate higher levels of urban development and economic activity.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #000000"></div><span class="legend-color-label">No lights</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #1a0a2e"></div><span class="legend-color-label">Rural areas</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #7b2d8e"></div><span class="legend-color-label">Suburban areas</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffcc33"></div><span class="legend-color-label">Urban centers</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffffff"></div><span class="legend-color-label">City cores</span></div></div>';
                sourceText = "VIIRS DNB | 500m resolution";
            }
            else if (endpoint === 'urban-heat-island') {
                titleText = "🔥 Urban Heat Island";
                descText = "Shows temperature differences between urban areas and surrounding rural areas. Cities are typically warmer due to human activities and infrastructure.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #2c7bb6"></div><span class="legend-color-label">Cooler areas</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffffbf"></div><span class="legend-color-label">Transition zones</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #d7191c"></div><span class="legend-color-label">Urban heat islands</span></div></div>';
                sourceText = "Landsat 8 + Land Cover";
            }
            else if (endpoint === 'light-pollution') {
                titleText = "💡 Light Pollution";
                descText = "Measures artificial sky brightness and light pollution levels. Higher levels indicate more severe light pollution affecting astronomy and ecosystems.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #000000"></div><span class="legend-color-label">Dark skies</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #1a0a2e"></div><span class="legend-color-label">Low pollution</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #8a3a9e"></div><span class="legend-color-label">Moderate pollution</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffaa44"></div><span class="legend-color-label">Severe pollution</span></div></div>';
                sourceText = "VIIRS DNB";
            }
            else if (endpoint === 'population-density') {
                titleText = "👥 Population Density";
                descText = "Shows population distribution in people per square kilometer. Higher densities (dark red) indicate major urban centers.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffffcc"></div><span class="legend-color-label">Low: 0-200</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #a1dab4"></div><span class="legend-color-label">200-500</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #41b6c4"></div><span class="legend-color-label">500-1000</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #2c7fb8"></div><span class="legend-color-label">1000-2000</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #253494"></div><span class="legend-color-label">2000-5000</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #800026"></div><span class="legend-color-label">High: 5000+</span></div></div>';
                sourceText = "WorldPop | 100m resolution";
            }
            // Water layers
            else if (endpoint === 'water' || endpoint === 'coastline') {
                titleText = endpoint === 'water' ? "💧 Water Bodies" : "🏖️ Coastline";
                descText = endpoint === 'water' ? "Shows permanent and seasonal water bodies including lakes, rivers, and reservoirs." : "Shows the Dutch coastline and water boundaries.";
                colorsHtml = '<div class="legend-colors"><div class="legend-color-item"><div class="legend-color-box" style="background: #0000ff"></div><span class="legend-color-label">Water / Coastline</span></div></div>';
                sourceText = "JRC Global Surface Water";
            }
            else if (endpoint === 'wetlands') {
                titleText = "🌿 Wetlands";
                descText = "Identifies marsh areas, swamps, and other wetland ecosystems important for biodiversity.";
                colorsHtml = '<div class="legend-colors"><div class="legend-color-item"><div class="legend-color-box" style="background: #4A90E2"></div><span class="legend-color-label">Wetland areas</span></div></div>';
                sourceText = "ESA WorldCover";
            }
            // TRANSPORTATION LAYERS - Specific legends for each
            else if (endpoint === 'roads') {
                titleText = "🛣️ Road Network";
                descText = "Major road networks and highways detected using Sentinel-1 SAR data. Red areas indicate road corridors and transportation infrastructure across the Netherlands, including highways, main roads, and urban streets.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FF6B6B"></div><span class="legend-color-label">Highways & Major Roads</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FF9999"></div><span class="legend-color-label">Secondary Roads</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFCCCC"></div><span class="legend-color-label">Local Streets</span></div></div>';
                sourceText = "Sentinel-1 SAR | 10m resolution | 2023 data";
            }
            else if (endpoint === 'railways') {
                titleText = "🚂 Railway Network";
                descText = "Railway corridors and train lines identified using VIIRS nighttime lights and land cover classification. Shows major rail connections between cities, high-speed lines, and regional train routes.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #8B4513"></div><span class="legend-color-label">High-speed rail</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #CD853F"></div><span class="legend-color-label">Intercity lines</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #DEB887"></div><span class="legend-color-label">Regional lines</span></div></div>';
                sourceText = "VIIRS + Land Cover | 500m resolution";
            }
            else if (endpoint === 'metro') {
                titleText = "🚇 Metro/Subway Network";
                descText = "Underground and metro lines in urban areas, identified through high-density urban classification. Shows rapid transit networks serving major Dutch cities including Amsterdam, Rotterdam, and The Hague.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFD700"></div><span class="legend-color-label">Metro lines</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFEC8B"></div><span class="legend-color-label">Metro stations</span></div></div>';
                sourceText = "Urban classification | VIIRS nightlights";
            }
            else if (endpoint === 'tram') {
                titleText = "🚊 Tram/Light Rail Network";
                descText = "Tram and light rail networks serving urban and suburban areas. Provides sustainable public transportation options for daily commuting within cities.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FF69B4"></div><span class="legend-color-label">Tram lines</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFB6C1"></div><span class="legend-color-label">Tram stops</span></div></div>';
                sourceText = "Urban transit classification | 10m resolution";
            }
            else if (endpoint === 'bus') {
                titleText = "🚌 Bus Network";
                descText = "Bus routes and coverage areas in urban and suburban regions. Essential for public transportation planning and accessibility analysis.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #87CEEB"></div><span class="legend-color-label">Bus routes</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #B0E0E6"></div><span class="legend-color-label">Bus stops</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #E0FFFF"></div><span class="legend-color-label">Coverage areas</span></div></div>';
                sourceText = "Urban density analysis | OpenStreetMap derived";
            }
            else if (endpoint === 'cycling') {
                titleText = "🚲 Cycling Network";
                descText = "Dedicated bike paths and cycling infrastructure across the Netherlands, known for its extensive cycling network. Shows bike lanes, cycle highways, and recreational paths.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #32CD32"></div><span class="legend-color-label">Cycle highways</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #66FF66"></div><span class="legend-color-label">Local bike paths</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #99FF99"></div><span class="legend-color-label">Recreational routes</span></div></div>';
                sourceText = "Sentinel-2 + Green corridor analysis";
            }
            else if (endpoint === 'transport-hubs') {
                titleText = "🚉 Transport Hubs";
                descText = "Major transportation hubs including train stations, airports, and bus terminals. Key nodes in the transportation network connecting different modes of travel.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #DC143C"></div><span class="legend-color-label">Major hubs</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FF4444"></div><span class="legend-color-label">Regional hubs</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FF6666"></div><span class="legend-color-label">Local stations</span></div></div>';
                sourceText = "VIIRS + Population density analysis";
            }
            // Water indices
            else if (endpoint === 'ndwi') {
                titleText = "💧 NDWI - Water Index";
                descText = "Normalized Difference Water Index highlights water bodies. Positive values (blue) indicate water, negative values indicate land.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #8B4513"></div><span class="legend-color-label">Land</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFFFFF"></div><span class="legend-color-label">Transition</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #0000FF"></div><span class="legend-color-label">Water bodies</span></div></div>';
                sourceText = "Sentinel-2 | 10m resolution";
            }
            else if (endpoint === 'ndbi') {
                titleText = "🏙️ NDBI - Urban Index";
                descText = "Normalized Difference Built-up Index highlights urban and built-up areas. Higher values (red) indicate denser urban development.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #228B22"></div><span class="legend-color-label">Vegetation</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFFF00"></div><span class="legend-color-label">Transition</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FF0000"></div><span class="legend-color-label">Urban/Built-up</span></div></div>';
                sourceText = "Landsat 8 | 30m resolution";
            }
            else if (endpoint === 'treecover') {
                titleText = "🌳 Tree Cover Density";
                descText = "Shows the percentage of tree canopy coverage per pixel. Higher values (green) indicate denser forest cover.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffffff"></div><span class="legend-color-label">0% (No cover)</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #90EE90"></div><span class="legend-color-label">50% (Moderate)</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #228b22"></div><span class="legend-color-label">100% (Dense forest)</span></div></div>';
                sourceText = "Hansen Global Forest Change";
            }
            // Default for any other layers
            else {
                // For any other layers, show a meaningful default
                if (layerName.includes("Aspect")) {
                    titleText = "🧭 Aspect Map";
                    descText = "Shows the direction that slopes face. Important for understanding solar exposure, wind patterns, and ecological conditions.";
                    colorsHtml = '<div class="legend-colors">' +
                        '<div class="legend-color-item"><div class="legend-color-box" style="background: #d73027"></div><span class="legend-color-label">North (0°)</span></div>' +
                        '<div class="legend-color-item"><div class="legend-color-box" style="background: #fc8d59"></div><span class="legend-color-label">East (90°)</span></div>' +
                        '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffffbf"></div><span class="legend-color-label">South (180°)</span></div>' +
                        '<div class="legend-color-item"><div class="legend-color-box" style="background: #74add1"></div><span class="legend-color-label">West (270°)</span></div></div>';
                    sourceText = "Derived from SRTM DEM";
                } else {
                    colorsHtml = '<div class="legend-colors"><div class="legend-color-item"><div class="legend-color-box" style="background: linear-gradient(90deg, #2c7bb6, #abd9e9, #ffffbf, #fdae61, #d7191c); width: 100%; height: 20px; border-radius: 4px;"></div><span class="legend-color-label">Low → High Intensity</span></div></div>';
                }
            }
            
            document.getElementById('legendContent').innerHTML = `
                <div class="legend-title"><i class="fas fa-info-circle"></i> ${titleText}</div>
                <div class="legend-desc">${descText}</div>
                <div class="legend-title"><i class="fas fa-palette"></i> Color Scale</div>
                ${colorsHtml}
                <div class="legend-source"><i class="fas fa-database"></i> ${sourceText}</div>
            `;
            document.getElementById('legendPanel').classList.add('show');
            // Auto-hide after 20 seconds
            setTimeout(() => { if(document.getElementById('legendPanel').classList.contains('show')) closeLegend(); }, 20000);
        }'''

# Use regex to replace the function
import re
pattern = r'function showLegend\(layerName, endpoint\) \{.*?\n        \}'
content = re.sub(pattern, new_function, content, flags=re.DOTALL)

with open('index.html', 'w') as f:
    f.write(content)

print("✅ Fixed transportation legends - each layer now has specific legend")
