from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Farmer, Farm, Crop, HarvestRecord


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model."""
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password']
        extra_kwargs = {
            'password': {'write_only': True}
        }

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        return user


class FarmerSerializer(serializers.ModelSerializer):
    """Serializer for Farmer model."""
    
    class Meta:
        model = Farmer
        fields = ['id', 'user', 'name', 'email', 'phone', 'location', 'created_at', 'updated_at']
        read_only_fields = ['user', 'created_at', 'updated_at']

    def create(self, validated_data):
        # Get the authenticated user - authentication is required
        request = self.context.get('request')
        if not request or not request.user.is_authenticated:
            raise serializers.ValidationError("Authentication required to create farmer profile")
        
        # Check if user already has a farmer
        if hasattr(request.user, 'farmer'):
            raise serializers.ValidationError("This user already has a farmer profile")
        
        user = request.user
        farmer = Farmer.objects.create(user=user, **validated_data)
        return farmer


class FarmerListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing farmers."""
    class Meta:
        model = Farmer
        fields = ['id', 'name', 'email', 'phone', 'location', 'created_at']


class FarmSerializer(serializers.ModelSerializer):
    """Serializer for Farm model."""
    farmer_name = serializers.CharField(source='farmer.name', read_only=True)
    
    class Meta:
        model = Farm
        fields = ['id', 'farmer', 'farmer_name', 'farm_name', 'total_area', 'soil_type', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class FarmListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing farms."""
    farmer_name = serializers.CharField(source='farmer.name', read_only=True)
    
    class Meta:
        model = Farm
        fields = ['id', 'farm_name', 'farmer_name', 'total_area', 'soil_type', 'created_at']


class CropSerializer(serializers.ModelSerializer):
    """Serializer for Crop model."""
    farm_name = serializers.CharField(source='farm.farm_name', read_only=True)
    
    class Meta:
        model = Crop
        fields = ['id', 'farm', 'farm_name', 'crop_name', 'sowing_date', 'expected_harvest_date', 'status', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class CropListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing crops."""
    farm_name = serializers.CharField(source='farm.farm_name', read_only=True)
    
    class Meta:
        model = Crop
        fields = ['id', 'farm_name', 'crop_name', 'sowing_date', 'expected_harvest_date', 'status']


class CropStatusUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating crop status."""
    class Meta:
        model = Crop
        fields = ['status']


class HarvestRecordSerializer(serializers.ModelSerializer):
    """Serializer for HarvestRecord model."""
    crop_name = serializers.CharField(source='crop.crop_name', read_only=True)
    farm_name = serializers.CharField(source='crop.farm.farm_name', read_only=True)
    total_revenue = serializers.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        read_only=True
    )
    
    class Meta:
        model = HarvestRecord
        fields = ['id', 'crop', 'crop_name', 'farm_name', 'harvest_date', 'yield_quantity', 'market_price_per_kg', 'total_revenue', 'created_at', 'updated_at']
        read_only_fields = ['created_at', 'updated_at']


class HarvestRecordListSerializer(serializers.ModelSerializer):
    """Simplified serializer for listing harvest records."""
    crop_name = serializers.CharField(source='crop.crop_name', read_only=True)
    total_revenue = serializers.DecimalField(
        max_digits=12, 
        decimal_places=2, 
        read_only=True
    )
    
    class Meta:
        model = HarvestRecord
        fields = ['id', 'crop_name', 'harvest_date', 'yield_quantity', 'market_price_per_kg', 'total_revenue']


class DashboardSerializer(serializers.Serializer):
    """Serializer for dashboard statistics."""
    total_farmers = serializers.IntegerField()
    total_farms = serializers.IntegerField()
    total_crops = serializers.IntegerField()
    total_harvested_yield = serializers.DecimalField(max_digits=15, decimal_places=2)
    total_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)


class CropRevenueSerializer(serializers.Serializer):
    """Serializer for crop revenue statistics."""
    crop_id = serializers.IntegerField()
    crop_name = serializers.CharField()
    farm_name = serializers.CharField()
    total_yield = serializers.DecimalField(max_digits=15, decimal_places=2)
    total_revenue = serializers.DecimalField(max_digits=15, decimal_places=2)


class UserRegistrationSerializer(serializers.ModelSerializer):
    """Serializer for user registration."""
    password = serializers.CharField(write_only=True, required=True)
    password_confirm = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'password_confirm']
    
    def validate(self, data):
        if data['password'] != data['password_confirm']:
            raise serializers.ValidationError("Passwords do not match")
        return data
    
    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user
