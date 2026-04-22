import re

with open('index.html', 'r') as f:
    content = f.read()

# Fix the showLegend function to handle missing legends gracefully
old_function = '''function showLegend(layerName, endpoint) {
            const legend = layerLegends[endpoint];
            if (legend) {
                document.getElementById('legendTitle').innerHTML = legend.title;
                let colorsHtml = '';
                if (legend.colors) {
                    colorsHtml = '<div class="legend-colors">' + legend.colors.map(c => {
                        let colorMatch = c.match(/#[0-9a-fA-F]{6}/);
                        let colorCode = colorMatch ? colorMatch[0] : '#888888';
                        let textWithoutColor = c.replace(/#[0-9a-fA-F]{6}/, '').replace(/-/, '');
                        return `<div class="legend-color-item"><div class="legend-color-box" style="background: ${colorCode}"></div><span class="legend-color-label">${textWithoutColor}</span></div>`;
                    }).join('') + '</div>';
                }
                document.getElementById('legendContent').innerHTML = `
                    <div class="legend-title"><i class="fas fa-chart-bar"></i> Interpretation</div>
                    <div class="legend-desc">${legend.desc}</div>
                    <div class="legend-title"><i class="fas fa-palette"></i> Color Scale</div>
                    ${colorsHtml}
                    <div class="legend-source"><i class="fas fa-database"></i> ${legend.source}</div>
                `;
                document.getElementById('legendPanel').classList.add('show');
            } else {
                document.getElementById('legendContent').innerHTML = `
                    <div class="legend-title"><i class="fas fa-layer-group"></i> ${layerName}</div>
                    <div class="legend-desc">Professional geospatial layer for the Netherlands using satellite Earth observation data.</div>
                    <div class="legend-source"><i class="fas fa-satellite"></i> Source: Earth Engine / Satellite Imagery</div>
                `;
                document.getElementById('legendPanel').classList.add('show');
            }
            // Auto-hide after 20 seconds
            setTimeout(() => { if(document.getElementById('legendPanel').classList.contains('show')) closeLegend(); }, 20000);
        }'''

new_function = '''function showLegend(layerName, endpoint) {
            // Default legend for all layers
            let titleText = layerName;
            let descText = "Professional geospatial layer for the Netherlands using satellite Earth observation data. Click on layer cards to load and visualize different environmental, transportation, and climate datasets.";
            let sourceText = "Earth Engine / Satellite Imagery";
            let colorsHtml = '<div class="legend-colors"><div class="legend-color-item"><div class="legend-color-box" style="background: linear-gradient(90deg, #2c7bb6, #abd9e9, #ffffbf, #fdae61, #d7191c); width: 100%; height: 20px; border-radius: 4px;"></div><span class="legend-color-label">Low → High Intensity</span></div></div>';
            
            // Specific legends for known layers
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
            } else if (endpoint === 'ndvi') {
                titleText = "🌿 NDVI - Vegetation Health";
                descText = "Normalized Difference Vegetation Index measures vegetation density and health. Higher values (green) indicate healthy, dense vegetation. Lower values (brown) represent bare soil, urban areas, or water.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #8B3A3A"></div><span class="legend-color-label">Barren/Urban</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #D2B48C"></div><span class="legend-color-label">Sparse vegetation</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #FFFF00"></div><span class="legend-color-label">Moderate vegetation</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #90EE90"></div><span class="legend-color-label">Healthy vegetation</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #006400"></div><span class="legend-color-label">Very healthy vegetation</span></div></div>';
                sourceText = "Sentinel-2 | 10m resolution";
            } else if (endpoint === 'lulc') {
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
            } else if (endpoint === 'elevation') {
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
            } else if (endpoint === 'nightlights') {
                titleText = "🌙 Nighttime Lights";
                descText = "Shows artificial light intensity at night. Brighter areas (yellow/white) indicate higher levels of urban development and economic activity.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #000000"></div><span class="legend-color-label">No lights</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #1a0a2e"></div><span class="legend-color-label">Rural areas</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #7b2d8e"></div><span class="legend-color-label">Suburban areas</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffcc33"></div><span class="legend-color-label">Urban centers</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffffff"></div><span class="legend-color-label">City cores</span></div></div>';
                sourceText = "VIIRS DNB | 500m resolution";
            } else if (endpoint === 'population-density') {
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
            } else if (endpoint === 'roads' || endpoint === 'railways' || endpoint === 'metro' || endpoint === 'tram' || endpoint === 'bus' || endpoint === 'cycling' || endpoint === 'transport-hubs') {
                titleText = "🚉 " + layerName;
                descText = "Transportation infrastructure layer showing " + layerName.toLowerCase() + " across the Netherlands. Useful for urban planning, navigation, and infrastructure analysis.";
                colorsHtml = '<div class="legend-colors"><div class="legend-color-item"><div class="legend-color-box" style="background: #FF6B6B"></div><span class="legend-color-label">Transportation corridors</span></div></div>';
                sourceText = "Sentinel-1 SAR / VIIRS | Multiple resolutions";
            } else if (endpoint === 'water' || endpoint === 'coastline') {
                titleText = "💧 " + layerName;
                descText = "Water bodies and coastline detection for the Netherlands. Essential for water resource management and coastal monitoring.";
                colorsHtml = '<div class="legend-colors"><div class="legend-color-item"><div class="legend-color-box" style="background: #0000ff"></div><span class="legend-color-label">Water bodies / Coastline</span></div></div>';
                sourceText = "JRC Global Surface Water";
            } else if (endpoint === 'slope') {
                titleText = "📐 Slope Map";
                descText = "Shows the steepness of terrain measured in degrees. Important for identifying areas prone to erosion or suitable for construction.";
                colorsHtml = '<div class="legend-colors">' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #4575b4"></div><span class="legend-color-label">Flat: 0-5°</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #91bfdb"></div><span class="legend-color-label">Gentle: 5-10°</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #ffffbf"></div><span class="legend-color-label">Moderate: 10-15°</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #fc8d59"></div><span class="legend-color-label">Steep: 15-20°</span></div>' +
                    '<div class="legend-color-item"><div class="legend-color-box" style="background: #d73027"></div><span class="legend-color-label">Very Steep: 20-30°</span></div></div>';
                sourceText = "Derived from SRTM DEM";
            } else if (endpoint === 'hillshade') {
                titleText = "🌄 Hillshade";
                descText = "Creates a 3D-like visualization of terrain by simulating sunlight and shadows. Helps understand topographic features.";
                colorsHtml = '<div class="legend-colors"><div class="legend-color-item"><div class="legend-color-box" style="background: linear-gradient(90deg, #000000, #FFFFFF); width: 100%; height: 20px; border-radius: 4px;"></div><span class="legend-color-label">Shadow → Light</span></div></div>';
                sourceText = "Derived from SRTM DEM";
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

# Replace the function
content = content.replace(old_function, new_function)

with open('index.html', 'w') as f:
    f.write(content)

print("✅ Fixed legend function for all layers")
