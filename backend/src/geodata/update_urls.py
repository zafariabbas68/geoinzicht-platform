import re

with open('urls.py', 'r') as f:
    content = f.read()

# Find the position to insert new endpoints (before the last closing bracket)
transport_endpoints = '''
    # Transportation Networks
    path('gee/roads/', views.get_road_network_data, name='gee-roads'),
    path('gee/railways/', views.get_railway_network_data, name='gee-railways'),
    path('gee/metro/', views.get_metro_network_data, name='gee-metro'),
    path('gee/tram/', views.get_tram_network_data, name='gee-tram'),
    path('gee/bus/', views.get_bus_network_data, name='gee-bus'),
    path('gee/cycling/', views.get_cycling_network_data, name='gee-cycling'),
    path('gee/transport-hubs/', views.get_transport_hubs_data, name='gee-transport-hubs'),
'''

# Check if already exists
if 'get_road_network_data' not in content:
    # Insert before the last ']'
    content = content.replace('    # Environmental', transport_endpoints + '\n    # Environmental')
    with open('urls.py', 'w') as f:
        f.write(content)
    print("✅ Added transportation endpoints to urls.py")
else:
    print("✅ Transportation endpoints already exist")
