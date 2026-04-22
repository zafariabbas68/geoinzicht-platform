import re

with open('index.html', 'r') as f:
    content = f.read()

# Find the removeLayer function and modify it
old_remove = '''function removeLayer(i){ map.removeLayer(activeLayers[i].layer); activeLayers.splice(i,1); updateActiveLayers(); showToast('Layer removed'); closeLegend(); }'''

new_remove = '''function removeLayer(i){ 
            map.removeLayer(activeLayers[i].layer); 
            activeLayers.splice(i,1); 
            updateActiveLayers(); 
            showToast('Layer removed'); 
            if(activeLayers.length === 0) closeLegend(); 
        }'''

content = content.replace(old_remove, new_remove)

with open('index.html', 'w') as f:
    f.write(content)

print("✅ Updated removeLayer function - legend closes only when no layers remain")
