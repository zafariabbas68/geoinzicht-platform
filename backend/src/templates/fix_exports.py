import re

with open('index.html', 'r') as f:
    content = f.read()

# Fix the export functions
new_export_functions = '''
        // Export Functions - FIXED
        function exportMapAsImage() {
            showLoading('Exporting map as PNG...');
            // Small delay to ensure map is rendered
            setTimeout(() => {
                const canvas = document.querySelector('#map canvas');
                if (canvas) {
                    try {
                        const timestamp = new Date().toISOString().slice(0,19).replace(/:/g, '-');
                        const link = document.createElement('a');
                        link.download = `geoinzicht_map_${timestamp}.png`;
                        link.href = canvas.toDataURL('image/png');
                        link.click();
                        showToast('✓ Map exported as PNG');
                    } catch(e) {
                        showToast('❌ Export failed: ' + e.message);
                    }
                } else {
                    showToast('❌ Canvas not found');
                }
                hideLoading();
            }, 300);
        }
        
        function exportLayerData() {
            if (activeLayersArr.length === 0) {
                showToast('⚠️ No active layers to export');
                return;
            }
            let csvContent = 'Layer Name,Status,Type\n';
            activeLayersArr.forEach(layer => {
                csvContent += `"${layer.name}",Active,Geospatial Layer\n`;
            });
            const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
            const link = document.createElement('a');
            const url = URL.createObjectURL(blob);
            const timestamp = new Date().toISOString().slice(0,19).replace(/:/g, '-');
            link.href = url;
            link.setAttribute('download', `geoinzicht_layers_${timestamp}.csv`);
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            URL.revokeObjectURL(url);
            showToast(`✓ Exported ${activeLayersArr.length} layers to CSV`);
        }
        
        function copyCoordinates() {
            const center = map.getView().getCenter();
            const lonLat = ol.proj.toLonLat(center);
            const coordsText = `${lonLat[0].toFixed(6)}, ${lonLat[1].toFixed(6)}`;
            navigator.clipboard.writeText(coordsText).then(() => {
                showToast(`✓ Coordinates copied: ${coordsText}`);
            }).catch(() => {
                showToast('❌ Failed to copy coordinates');
            });
        }
'''

# Find and replace the old export functions
pattern = r'function exportMapAsImage\(\) \{.*?\n        \}\s+function exportLayerData\(\) \{.*?\n        \}\s+function copyCoordinates\(\) \{.*?\n        \}'
content = re.sub(pattern, new_export_functions, content, flags=re.DOTALL)

with open('index.html', 'w') as f:
    f.write(content)

print("✅ Fixed export functions")
