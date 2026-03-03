from django.db import models
from django.contrib.auth.models import User


class Farmer(models.Model):
    """Model representing a farmer in the farm management system."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='farmer')
    name = models.CharField(max_length=200)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    location = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ['-created_at']


class Farm(models.Model):
    """Model representing a farm owned by a farmer."""
    SOIL_TYPES = [
        ('clay', 'Clay'),
        ('sandy', 'Sandy'),
        ('loamy', 'Loamy'),
        ('silty', 'Silty'),
        ('peaty', 'Peaty'),
        ('chalky', 'Chalky'),
        ('black', 'Black'),
        ('red', 'Red'),
    ]
    
    farmer = models.ForeignKey(Farmer, on_delete=models.CASCADE, related_name='farms')
    farm_name = models.CharField(max_length=200)
    total_area = models.DecimalField(max_digits=10, decimal_places=2, help_text="Area in acres")
    soil_type = models.CharField(max_length=50, choices=SOIL_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.farm_name} - {self.farmer.name}"

    class Meta:
        ordering = ['-created_at']


class Crop(models.Model):
    """Model representing a crop planted in a farm."""
    STATUS_CHOICES = [
        ('Growing', 'Growing'),
        ('Harvested', 'Harvested'),
    ]
    
    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name='crops')
    crop_name = models.CharField(max_length=200)
    sowing_date = models.DateField()
    expected_harvest_date = models.DateField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Growing')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.crop_name} - {self.farm.farm_name}"

    class Meta:
        ordering = ['-created_at']


class HarvestRecord(models.Model):
    """Model representing a harvest record for a crop."""
    crop = models.ForeignKey(Crop, on_delete=models.CASCADE, related_name='harvest_records')
    harvest_date = models.DateField()
    yield_quantity = models.DecimalField(max_digits=12, decimal_places=2, help_text="Yield in kg")
    market_price_per_kg = models.DecimalField(max_digits=10, decimal_places=2, help_text="Price per kg")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Harvest of {self.crop.crop_name} on {self.harvest_date}"

    @property
    def total_revenue(self):
        """Calculate total revenue for this harvest."""
        return self.yield_quantity * self.market_price_per_kg

    class Meta:
        ordering = ['-harvest_date']
