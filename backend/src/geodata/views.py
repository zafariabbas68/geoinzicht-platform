import requests
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def proxy_wms_request(request):
    """Proxy WMS requests to avoid CORS"""
    if request.method == 'OPTIONS':
        response = HttpResponse()
        response['Access-Control-Allow-Origin'] = '*'
        response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        response['Access-Control-Allow-Headers'] = '*'
        return response
    
    target_url = request.GET.get('url')
    if not target_url:
        return JsonResponse({'error': 'Missing url parameter'}, status=400)
    
    # Get all parameters except 'url'
    params = {k: v for k, v in request.GET.items() if k != 'url'}
    
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        }
        response = requests.get(target_url, params=params, headers=headers, timeout=30)
        response.raise_for_status()
        
        django_response = HttpResponse(
            response.content, 
            content_type=response.headers.get('Content-Type', 'image/png')
        )
        django_response['Access-Control-Allow-Origin'] = '*'
        django_response['Access-Control-Allow-Methods'] = 'GET, OPTIONS'
        return django_response
    except requests.RequestException as e:
        return JsonResponse({'error': str(e)}, status=500)

def pdok_datasets(request):
    """Get list of PDOK datasets (for compatibility)"""
    datasets = [
        {'id': 1, 'name': 'Bodemkaart', 'wms_url': 'https://geodata.nationaalgeoregister.nl/bodembedelden/wms', 'layer': 'bodembedelden'},
        {'id': 2, 'name': 'Luchtfoto', 'wms_url': 'https://service.pdok.nl/luchtfoto/ortho25/wms/v1_0', 'layer': 'ortho25'},
    ]
    return JsonResponse({'success': True, 'datasets': datasets})
