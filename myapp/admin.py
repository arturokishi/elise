from django.contrib import admin
from django.urls import path, reverse
from django.template.response import TemplateResponse
from django.db.models import Sum
from django.http import HttpResponseRedirect
from .models import Supply, Constructor, Selection, PooledOrderPlaceholder, PriceTier

class PriceTierInline(admin.TabularInline):
    model = PriceTier
    extra = 1

class SupplyAdmin(admin.ModelAdmin):
    list_display = ('name', 'unit_price')
    inlines = [PriceTierInline]

class ConstructorAdmin(admin.ModelAdmin):
    list_display = ('user',)

class SelectionAdmin(admin.ModelAdmin):
    list_display = ('constructor', 'supply', 'quantity')
    list_filter = ('constructor', 'supply')

class PooledOrderAdmin(admin.ModelAdmin):
    def changelist_view(self, request, extra_context=None):
        # Redirect to your custom pooled orders page
        return HttpResponseRedirect(reverse('admin:pooled-orders'))

# Register dummy model for pooled orders link
admin.site.register(PooledOrderPlaceholder, PooledOrderAdmin)

# Register your actual models
admin.site.register(Supply, SupplyAdmin)
admin.site.register(Constructor, ConstructorAdmin)
admin.site.register(Selection, SelectionAdmin)
admin.site.register(PriceTier)  # optional

# Add custom admin URL for pooled orders page
original_get_urls = admin.site.get_urls

def get_custom_admin_urls():
    custom_urls = [
        path('pooled-orders/', admin.site.admin_view(pooled_orders_view), name='pooled-orders'),
    ]
    return custom_urls + original_get_urls()

admin.site.get_urls = get_custom_admin_urls

def pooled_orders_view(request):
    pooled_data = (
        Selection.objects
        .values('supply__name')
        .annotate(total_quantity=Sum('quantity'))
        .order_by('supply__name')
    )
    return TemplateResponse(request, "admin/pooled_orders.html", {
        'title': "Pooled Order Summary",
        'pooled_data': pooled_data,
    })




