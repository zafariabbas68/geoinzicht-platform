import time
import logging
from django.utils.deprecation import MiddlewareMixin
from django.core.cache import cache
from django.http import JsonResponse
import json

logger = logging.getLogger(__name__)

class RequestLoggingMiddleware(MiddlewareMixin):
    """Log all API requests for monitoring"""
    
    def process_request(self, request):
        request.start_time = time.time()
        
        # Log request details for debugging
        logger.debug(f"Request: {request.method} {request.path} - User: {request.user}")
        
        return None
    
    def process_response(self, request, response):
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time
            
            # Log slow requests (> 1 second)
            if duration > 1.0:
                logger.warning(f"Slow request: {request.path} took {duration:.2f} seconds")
            
            # Add response header with duration
            response['X-Response-Time'] = f"{duration:.3f}s"
        
        return response

class PerformanceMiddleware(MiddlewareMixin):
    """Cache responses for better performance"""
    
    def process_request(self, request):
        # Skip caching for POST, PUT, DELETE
        if request.method != 'GET':
            return None
            
        # Check cache for this request
        cache_key = f"response_cache:{request.path}:{request.GET.urlencode()}"
        cached_response = cache.get(cache_key)
        
        if cached_response:
            logger.debug(f"Cache hit for {request.path}")
            return JsonResponse(cached_response, safe=False)
        
        return None
    
    def process_response(self, request, response):
        # Cache GET responses for 5 minutes
        if request.method == 'GET' and response.status_code == 200:
            cache_key = f"response_cache:{request.path}:{request.GET.urlencode()}"
            
            # Don't cache large responses (> 1MB)
            if len(response.content) < 1048576:
                try:
                    response_data = json.loads(response.content)
                    cache.set(cache_key, response_data, 300)  # 5 minutes
                except:
                    pass
        
        return response

class SecurityHeadersMiddleware(MiddlewareMixin):
    """Add security headers to all responses"""
    
    def process_response(self, request, response):
        response['X-Content-Type-Options'] = 'nosniff'
        response['X-Frame-Options'] = 'DENY'
        response['X-XSS-Protection'] = '1; mode=block'
        response['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        response['Permissions-Policy'] = 'geolocation=(), camera=(), microphone=()'
        
        return response
