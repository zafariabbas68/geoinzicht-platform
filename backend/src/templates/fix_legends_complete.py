import re

with open('index.html', 'r') as f:
    content = f.read()

# Replace the showLegend function with complete detailed legends
new_legend_function = '''function showLegend(layerName, endpoint) {
            const legendPanel = document.getElementById('legendPanel');
            const legendContent = document.getElementById('legendContent');
            
            let legendHtml = '';
            
            // Detailed legends for specific layers
            if (endpoint === 'lst') {
                legendHtml = `
                    <div class="legend-desc"><strong>🌡️ Land Surface Temperature</strong><br>Measures the temperature of the Earth's surface using thermal infrared bands from Landsat 8 satellites. Higher values (red) indicate warmer surfaces like urban areas, while lower values (blue) represent cooler surfaces like water bodies and forests.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #2c7bb6"></div><span class="legend-color-label">🔵 Cool: 10-15°C</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #abd9e9"></div><span class="legend-color-label">🔷 Mild: 15-20°C</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #ffffbf"></div><span class="legend-color-label">🟡 Moderate: 20-25°C</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #fdae61"></div><span class="legend-color-label">🟠 Warm: 25-30°C</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #d7191c"></div><span class="legend-color-label">🔴 Hot: 30-35°C</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Landsat 8 | 30m resolution | Summer composite</div>
                `;
            } else if (endpoint === 'ndvi') {
                legendHtml = `
                    <div class="legend-desc"><strong>🌿 NDVI - Vegetation Health</strong><br>Normalized Difference Vegetation Index measures vegetation density and health. Higher values (green) indicate healthy, dense vegetation. Lower values (brown) represent bare soil, urban areas, or water.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #8B3A3A"></div><span class="legend-color-label">🟤 Barren/Urban</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #D2B48C"></div><span class="legend-color-label">🟤 Sparse vegetation</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #FFFF00"></div><span class="legend-color-label">🟡 Moderate vegetation</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #90EE90"></div><span class="legend-color-label">🟢 Healthy vegetation</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #006400"></div><span class="legend-color-label">🌲 Very healthy vegetation</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Sentinel-2 | 10m resolution</div>
                `;
            } else if (endpoint === 'lulc') {
                legendHtml = `
                    <div class="legend-desc"><strong>🗺️ Land Use/Land Cover</strong><br>Classification of land surface into different types including forests, grasslands, croplands, built-up areas, and water bodies.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #006400"></div><span class="legend-color-label">🌲 Forests</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #8B4513"></div><span class="legend-color-label">🌿 Shrubland</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #90EE90"></div><span class="legend-color-label">🍃 Grassland</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #F5DEB3"></div><span class="legend-color-label">🌾 Cropland</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #FF0000"></div><span class="legend-color-label">🏙️ Built-up</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #0000FF"></div><span class="legend-color-label">💧 Water</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> ESA WorldCover | 10m resolution | 2020</div>
                `;
            } else if (endpoint === 'elevation') {
                legendHtml = `
                    <div class="legend-desc"><strong>⛰️ Digital Elevation Model</strong><br>Shows the elevation of the Earth's surface above sea level. Lower elevations (green) represent lowlands, while higher elevations (brown/white) represent hills and elevated areas.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #006400"></div><span class="legend-color-label">🟢 Low: 0-50m</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #90EE90"></div><span class="legend-color-label">🟢 50-100m</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #FFFF00"></div><span class="legend-color-label">🟡 100-150m</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #D2B48C"></div><span class="legend-color-label">🟤 150-200m</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #8B4513"></div><span class="legend-color-label">🟤 200-250m</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #FFFFFF"></div><span class="legend-color-label">⬜ High: 250-322m</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> SRTM | 30m resolution</div>
                `;
            } else if (endpoint === 'slope') {
                legendHtml = `
                    <div class="legend-desc"><strong>📐 Slope Map</strong><br>Shows the steepness of terrain measured in degrees. Important for identifying areas prone to erosion or suitable for construction.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #4575b4"></div><span class="legend-color-label">🔵 Flat: 0-5°</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #91bfdb"></div><span class="legend-color-label">🔷 Gentle: 5-10°</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #ffffbf"></div><span class="legend-color-label">🟡 Moderate: 10-15°</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #fc8d59"></div><span class="legend-color-label">🟠 Steep: 15-20°</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #d73027"></div><span class="legend-color-label">🔴 Very Steep: 20-30°</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Derived from SRTM DEM</div>
                `;
            } else if (endpoint === 'nightlights') {
                legendHtml = `
                    <div class="legend-desc"><strong>🌙 Nighttime Lights</strong><br>Shows artificial light intensity at night. Brighter areas (yellow/white) indicate higher levels of urban development and economic activity.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #000000"></div><span class="legend-color-label">⬛ No lights</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #1a0a2e"></div><span class="legend-color-label">🟣 Rural areas</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #7b2d8e"></div><span class="legend-color-label">🟣 Suburban areas</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #ffcc33"></div><span class="legend-color-label">🟡 Urban centers</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #ffffff"></div><span class="legend-color-label">⬜ City cores</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> VIIRS DNB | 500m resolution</div>
                `;
            } else if (endpoint === 'population-density') {
                legendHtml = `
                    <div class="legend-desc"><strong>👥 Population Density</strong><br>Shows population distribution in people per square kilometer. Higher densities (dark red) indicate major urban centers.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #ffffcc"></div><span class="legend-color-label">🟡 Low: 0-200</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #a1dab4"></div><span class="legend-color-label">🟢 200-500</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #41b6c4"></div><span class="legend-color-label">🔵 500-1000</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #2c7fb8"></div><span class="legend-color-label">🔵 1000-2000</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #253494"></div><span class="legend-color-label">🟣 2000-5000</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #800026"></div><span class="legend-color-label">🔴 High: 5000+</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> WorldPop | 100m resolution</div>
                `;
            } else if (endpoint === 'roads' || endpoint === 'railways' || endpoint === 'metro' || endpoint === 'tram' || endpoint === 'bus' || endpoint === 'cycling' || endpoint === 'transport-hubs') {
                let transportName = '';
                let transportIcon = '';
                if (endpoint === 'roads') { transportName = 'Road Network'; transportIcon = '🛣️'; }
                else if (endpoint === 'railways') { transportName = 'Railway Network'; transportIcon = '🚂'; }
                else if (endpoint === 'metro') { transportName = 'Metro/Subway'; transportIcon = '🚇'; }
                else if (endpoint === 'tram') { transportName = 'Tram/Light Rail'; transportIcon = '🚊'; }
                else if (endpoint === 'bus') { transportName = 'Bus Network'; transportIcon = '🚌'; }
                else if (endpoint === 'cycling') { transportName = 'Cycling Network'; transportIcon = '🚲'; }
                else { transportName = 'Transport Hubs'; transportIcon = '🚉'; }
                
                legendHtml = `
                    <div class="legend-desc"><strong>${transportIcon} ${transportName}</strong><br>Transportation infrastructure layer showing ${transportName.toLowerCase()} across the Netherlands. Useful for urban planning, navigation, and infrastructure analysis.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #FF6B6B"></div><span class="legend-color-label">🔴 Transportation corridors</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Sentinel-1 SAR / VIIRS | Multiple resolutions</div>
                `;
            } else if (endpoint === 'water' || endpoint === 'coastline') {
                legendHtml = `
                    <div class="legend-desc"><strong>💧 ${layerName}</strong><br>Water bodies and coastline detection for the Netherlands. Essential for water resource management and coastal monitoring.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #0000ff"></div><span class="legend-color-label">💙 Water / Coastline</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> JRC Global Surface Water</div>
                `;
            } else if (endpoint === 'wetlands') {
                legendHtml = `
                    <div class="legend-desc"><strong>🌿 Wetlands</strong><br>Identifies marsh areas, swamps, and other wetland ecosystems important for biodiversity and water purification.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #4A90E2"></div><span class="legend-color-label">💙 Wetland areas</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> ESA WorldCover</div>
                `;
            } else if (endpoint === 'ndwi') {
                legendHtml = `
                    <div class="legend-desc"><strong>💧 NDWI - Water Index</strong><br>Normalized Difference Water Index highlights water bodies. Positive values (blue) indicate water, negative values indicate land.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #8B4513"></div><span class="legend-color-label">🤎 Land</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #FFFFFF"></div><span class="legend-color-label">⬜ Transition</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #0000FF"></div><span class="legend-color-label">💙 Water bodies</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Sentinel-2 | 10m resolution</div>
                `;
            } else if (endpoint === 'ndbi') {
                legendHtml = `
                    <div class="legend-desc"><strong>🏙️ NDBI - Urban Index</strong><br>Normalized Difference Built-up Index highlights urban and built-up areas. Higher values (red) indicate denser urban development.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #228B22"></div><span class="legend-color-label">🌿 Vegetation</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #FFFF00"></div><span class="legend-color-label">🟡 Transition</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #FF0000"></div><span class="legend-color-label">🔴 Urban/Built-up</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Landsat 8 | 30m resolution</div>
                `;
            } else if (endpoint === 'treecover') {
                legendHtml = `
                    <div class="legend-desc"><strong>🌳 Tree Cover Density</strong><br>Shows the percentage of tree canopy coverage per pixel. Higher values (green) indicate denser forest cover.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #ffffff"></div><span class="legend-color-label">⬜ 0% (No cover)</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #90EE90"></div><span class="legend-color-label">🟢 50% (Moderate)</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #228b22"></div><span class="legend-color-label">🌲 100% (Dense forest)</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Hansen Global Forest Change</div>
                `;
            } else if (endpoint === 'urban-heat-island') {
                legendHtml = `
                    <div class="legend-desc"><strong>🔥 Urban Heat Island</strong><br>Shows temperature differences between urban areas and surrounding rural areas. Cities are typically warmer due to human activities and infrastructure.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #2c7bb6"></div><span class="legend-color-label">🔵 Cooler areas</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #ffffbf"></div><span class="legend-color-label">🟡 Transition zones</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #d7191c"></div><span class="legend-color-label">🔴 Urban heat islands</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Landsat 8 + Land Cover</div>
                `;
            } else if (endpoint === 'light-pollution') {
                legendHtml = `
                    <div class="legend-desc"><strong>💡 Light Pollution</strong><br>Measures artificial sky brightness and light pollution levels. Higher levels indicate more severe light pollution affecting astronomy and ecosystems.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #000000"></div><span class="legend-color-label">⬛ Dark skies</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #1a0a2e"></div><span class="legend-color-label">🟣 Low pollution</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #8a3a9e"></div><span class="legend-color-label">🟣 Moderate pollution</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #ffaa44"></div><span class="legend-color-label">🟡 Severe pollution</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> VIIRS DNB</div>
                `;
            } else if (endpoint === 'hillshade') {
                legendHtml = `
                    <div class="legend-desc"><strong>🌄 Hillshade</strong><br>Creates a 3D-like visualization of terrain by simulating sunlight and shadows. Helps understand topographic features.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: linear-gradient(90deg, #000000, #FFFFFF); width: 100%; height: 20px; border-radius: 4px;"></div><span class="legend-color-label">⬛ Shadow → Light ⬜</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Derived from SRTM DEM</div>
                `;
            } else if (endpoint === 'aspect') {
                legendHtml = `
                    <div class="legend-desc"><strong>🧭 Aspect Map</strong><br>Shows the direction that slopes face. Important for understanding solar exposure, wind patterns, and ecological conditions.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #d73027"></div><span class="legend-color-label">🔴 North (0°)</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #fc8d59"></div><span class="legend-color-label">🟠 East (90°)</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #ffffbf"></div><span class="legend-color-label">🟡 South (180°)</span></div>
                        <div class="legend-color-item"><div class="legend-color-box" style="background: #74add1"></div><span class="legend-color-label">🔵 West (270°)</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Derived from SRTM DEM</div>
                `;
            } else {
                legendHtml = `
                    <div class="legend-desc"><strong>${layerName}</strong><br>Professional geospatial layer for the Netherlands using satellite Earth observation data. Click on layer cards to load and visualize different environmental, transportation, and climate datasets.</div>
                    <div class="legend-colors">
                        <div class="legend-color-item"><div class="legend-color-box" style="background: linear-gradient(90deg, #2c7bb6, #abd9e9, #ffffbf, #fdae61, #d7191c); width: 100%; height: 20px; border-radius: 4px;"></div><span class="legend-color-label">Low → High Intensity</span></div>
                    </div>
                    <div class="legend-source"><i class="fas fa-database"></i> Earth Engine / Satellite Imagery</div>
                `;
            }
            
            legendContent.innerHTML = legendHtml;
            legendPanel.classList.add('show');
            
            // Auto-hide after 25 seconds
            setTimeout(() => { if(legendPanel.classList.contains('show')) closeLegend(); }, 25000);
        }'''

# Replace the old showLegend function
pattern = r'function showLegend\(layerName, endpoint\) \{.*?\n        \}'
content = re.sub(pattern, new_legend_function, content, flags=re.DOTALL)

with open('index.html', 'w') as f:
    f.write(content)

print("✅ Fixed legends - all layers now have detailed professional legends")
