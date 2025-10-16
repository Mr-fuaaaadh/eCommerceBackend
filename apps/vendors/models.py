from django.db import models

class Vendor(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('suspended', 'Suspended'),
    )
    
    user = models.OneToOneField('users.User', on_delete=models.CASCADE)
    store_name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    logo = models.ImageField(upload_to='vendor_logos/')
    description = models.TextField()
    gstin = models.CharField(max_length=15, unique=True)
    pan_number = models.CharField(max_length=10)
    business_address = models.TextField()
    commission_rate = models.DecimalField(max_digits=5, decimal_places=2, default=10.00)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=0.00)
    total_sales = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    is_featured = models.BooleanField(default=False)
    subscription_plan = models.CharField(max_length=50, default='basic')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.store_name