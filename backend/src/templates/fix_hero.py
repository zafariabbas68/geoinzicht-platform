import re

with open('index.html', 'r') as f:
    content = f.read()

# Find and fix the enterPlatform function
old_enter = 'window.enterPlatform = function() { document.getElementById(\'heroSection\').classList.add(\'hidden\'); showToast(\'Welcome to GeoInzicht Pro!\'); };'

# Check if the function exists, if not, add it
if 'enterPlatform' not in content:
    # Add the function near the other window functions
    new_enter = 'window.enterPlatform = function() { \n            document.getElementById(\'heroSection\').classList.add(\'hidden\'); \n            showToast(\'Welcome to GeoInzicht Pro!\'); \n        };'
    
    # Find a good place to insert (before window.toggleSidebar)
    content = content.replace('window.toggleSidebar = function()', new_enter + '\n        window.toggleSidebar = function()')
else:
    content = content.replace(old_enter, 'window.enterPlatform = function() { \n            const hero = document.getElementById(\'heroSection\');\n            if(hero) hero.classList.add(\'hidden\');\n            showToast(\'Welcome to GeoInzicht Pro!\');\n        };')

# Also ensure the hero section has the hidden class initially? No, it should be visible first
# Make sure the confirmBasemapAndEnter function also hides hero section
old_confirm = 'function confirmBasemapAndEnter() {'
new_confirm = 'function confirmBasemapAndEnter() { \n            document.getElementById(\'heroSection\').classList.add(\'hidden\');'

if 'confirmBasemapAndEnter' in content:
    content = content.replace('function confirmBasemapAndEnter() {', new_confirm)

with open('index.html', 'w') as f:
    f.write(content)

print("✅ Fixed hero section - you can now enter the platform")
