"""
Debug script to print all registered URLs
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.urls import get_resolver
from pprint import pprint

resolver = get_resolver()

def show_urls(urlpatterns, prefix=''):
    routes = []
    for pattern in urlpatterns:
        if hasattr(pattern, 'url_patterns'):
            # This is an included URLconf
            routes.extend(show_urls(pattern.url_patterns, prefix + str(pattern.pattern)))
        else:
            # This is a regular pattern
            route_str = prefix + str(pattern.pattern)
            routes.append(route_str)
    return routes

urls = show_urls(resolver.url_patterns)
print("All registered URLs:\n")
for url in sorted(urls):
    if 'school' in url.lower():
        print(url)
