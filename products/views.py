from django.shortcuts import render
from django.views import View
from django.http import HttpResponse
from .models import Product, Category, FeaturedProduct





class ProductListView(View):
    template_name = "../templates/products.html"

    def get(self, request):
        products = Product.objects.prefetch_related(
            "categories"
        ).all()

        categories = Category.objects.all()

        context = {
            "products": products,
            "categories": categories,
        }

        return render(request, self.template_name, context)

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
    template_name = "../templates/index.html"

    def get(self, request):
        featured_products = Product.objects.filter(
            featured_entry__is_enable=True,
            is_enable=True,
        ).order_by(
            "featured_entry__position",
            "-featured_entry__created_time",
        )[:4]

        context = {
            "featured_products": featured_products,
        }

        return render(request, self.template_name, context)
