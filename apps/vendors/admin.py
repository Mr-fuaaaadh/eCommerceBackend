from django.contrib import admin
from django.utils.html import format_html
from .models import Vendor

@admin.register(Vendor)
class VendorAdmin(admin.ModelAdmin):
    list_display = (
        'store_name',
        'user',
        'status_colored',
        'rating',
        'total_sales',
        'is_featured',
        'subscription_plan',
        'logo_preview',
        'created_at'
    )
    
    list_filter = (
        'status',
        'is_featured',
        'subscription_plan',
        'created_at'
    )
    
    search_fields = (
        'store_name', 
        'user__username', 
        'gstin', 
        'pan_number'
    )
    
    prepopulated_fields = {"slug": ("store_name",)}
    
    list_editable = ('is_featured', 'subscription_plan')
    
    ordering = ('-created_at',)
    
    readonly_fields = ('created_at', 'updated_at', 'rating', 'total_sales', 'logo_preview')
    
    fieldsets = (
        (None, {
            'fields': ('user', 'store_name', 'slug', 'logo', 'logo_preview', 'description', 'business_address')
        }),
        ('Tax & Legal', {
            'fields': ('gstin', 'pan_number')
        }),
        ('Sales & Rating', {
            'fields': ('commission_rate', 'rating', 'total_sales')
        }),
        ('Status & Subscription', {
            'fields': ('status', 'is_featured', 'subscription_plan')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    # Custom admin actions
    actions = ['make_approved', 'make_suspended', 'toggle_featured']
    
    # Custom methods
    def logo_preview(self, obj):
        if obj.logo:
            return format_html('<img src="{}" style="height:50px;"/>', obj.logo.url)
        return "-"
    logo_preview.short_description = 'Logo'
    
    def status_colored(self, obj):
        color = {
            'pending': 'orange',
            'approved': 'green',
            'suspended': 'red'
        }.get(obj.status, 'black')
        return format_html('<b><span style="color:{}">{}</span></b>', color, obj.status)
    status_colored.short_description = 'Status'
    
    # Custom actions
    def make_approved(self, request, queryset):
        updated = queryset.update(status='approved')
        self.message_user(request, f"{updated} vendor(s) marked as approved.")
    make_approved.short_description = "Mark selected vendors as Approved"

    def make_suspended(self, request, queryset):
        updated = queryset.update(status='suspended')
        self.message_user(request, f"{updated} vendor(s) marked as suspended.")
    make_suspended.short_description = "Mark selected vendors as Suspended"
    
    def toggle_featured(self, request, queryset):
        for vendor in queryset:
            vendor.is_featured = not vendor.is_featured
            vendor.save()
        self.message_user(request, "Toggled 'is_featured' for selected vendors.")
    toggle_featured.short_description = "Toggle Featured Status"
