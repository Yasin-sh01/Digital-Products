from django.contrib import admin

from products.models import Category, Product, File, FeaturedProduct

class FileInline(admin.TabularInline):
    model = File

admin.site.register(Category)

admin.site.register(Product,  inlines = [FileInline])
admin.site.site_header = 'Digital Products Admin'


@admin.register(FeaturedProduct)
class FeaturedProductAdmin(admin.ModelAdmin):
    list_display = ("product", "position", "is_enable", "created_time")
    list_editable = ("position", "is_enable")
    list_filter = ("is_enable",)
    search_fields = ("product__title",)
    ordering = ("position",)