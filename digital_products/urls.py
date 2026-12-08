from django.contrib import admin
from django.urls import path, include

from django.conf import settings
from django.conf.urls.static import static



urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('products.url_api')),
    path('', include('products.urls')),
    path('users/', include('users.urls')),
    path('cart/', include('orders.urls'))
]
if settings.IS_DEVEL:
    urlpatterns += static(settings.MEDIA_URL, document_root = settings.MEDIA_ROOT)