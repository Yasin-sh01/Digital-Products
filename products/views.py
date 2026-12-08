from django.shortcuts import render
from django.views import View
from django.http import HttpResponse
from .models import Product, Category

class ProductListView(View):
    def get(self, request):
        products = Product.objects.all()
        return render(request, '../templates/products.html', {'products': products})

class ProductDetailView(View):
    def get(self, request, pk):
        try:
            product = Product.objects.get(pk=pk)
            return render(request, '../templates/product_detail.html', {'product': product})
        except Product.DoesNotExist:
            return HttpResponse('Product not found', status=404)

class AboutView(View):
    def get(self, request):
        return render(request, "../templates/about.html") 

class ContactView(View):
    def get(self, request):
        return render(request, "../templates/contact.html") 

class IndexView(View):
    def get(self, request):
        return render(request, "../templates/index.html") 

