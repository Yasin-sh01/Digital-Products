from django.urls import path
from .views import ProductListView, ProductDetailView, AboutView, ContactView, IndexView

urlpatterns = [
    path('products/', ProductListView.as_view(), name='product_list'),
    path('products/<int:pk>/', ProductDetailView.as_view(), name='product_detail'),
    path('about/', AboutView.as_view(), name='about'),
    path('contact/', ContactView.as_view(), name='contact'),
    path('index/', IndexView.as_view(), name='index'),

]