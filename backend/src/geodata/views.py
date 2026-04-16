import requests
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt

@csrf_exempt
def proxy_wms_request(request):
    if request.method == 'GET':
        target_url = request.GET.get('url')
        if not target_url:
            return JsonResponse({'error': 'Missing url parameter'}, status=400)
        
        params = {k: v for k, v in request.GET.items() if k != 'url'}
        
        try:
            response = requests.get(target_url, params=params, timeout=30)
            response.raise_for_status()
            return HttpResponse(response.content, content_type=response.headers.get('Content-Type', 'image/png'))
        except requests.RequestException as e:
            return JsonResponse({'error': str(e)}, status=500)

def pdok_datasets(request):
    datasets = [
        {'id': 1, 'name': 'Bodemkaart', 'wms_url': 'https://geodata.nationaalgeoregister.nl/bodembedelden/wms', 'layer': 'bodembedelden'},
        {'id': 2, 'name': 'Luchtfoto', 'wms_url': 'https://service.pdok.nl/luchtfoto/ortho25/wms/v1_0', 'layer': 'ortho25'},
    ]
    return JsonResponse({'success': True, 'datasets': datasets})
