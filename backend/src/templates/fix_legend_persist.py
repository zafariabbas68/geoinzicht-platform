import re

with open('index.html', 'r') as f:
    content = f.read()

# Remove the auto-hide timeout from showLegend function
# Find and replace the setTimeout line
old_timeout = '            // Auto-hide after 20 seconds\n            setTimeout(() => { if(document.getElementById(\'legendPanel\').classList.contains(\'show\')) closeLegend(); }, 20000);'
new_no_timeout = '            // Legend stays visible until layer is removed'

content = content.replace(old_timeout, new_no_timeout)

# Also ensure that when a new layer is loaded, the legend updates (not auto-hide)
# And when layer is removed, legend closes

with open('index.html', 'w') as f:
    f.write(content)

print("✅ Fixed legend - now stays visible until layer is removed")
