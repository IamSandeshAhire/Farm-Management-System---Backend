from rest_framework import viewsets, status, generics
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated, AllowAny
from rest_framework.authtoken.models import Token
from rest_framework.throttling import UserRateThrottle, AnonRateThrottle
from django.db import models
from django.db.models import Sum, Count, F
from django.db.models.functions import Coalesce
from django.db.models import DecimalField
from django.shortcuts import get_object_or_404
from django.contrib.auth.models import User

from .models import Farmer, Farm, Crop, HarvestRecord
from .serializers import (
    FarmerSerializer, FarmerListSerializer, FarmSerializer, FarmListSerializer,
    CropSerializer, CropListSerializer, CropStatusUpdateSerializer,
    HarvestRecordSerializer, HarvestRecordListSerializer,
    DashboardSerializer, CropRevenueSerializer, UserRegistrationSerializer
)


class FarmerViewSet(viewsets.ModelViewSet):
    """ViewSet for Farmer CRUD operations."""
    queryset = Farmer.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return FarmerListSerializer
        return FarmerSerializer

    def get_queryset(self):
        queryset = Farmer.objects.select_related('user')
        
        # Search functionality
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                models.Q(name__icontains=search) |
                models.Q(email__icontains=search) |
                models.Q(location__icontains=search)
            )
        
        return queryset

    def create(self, request, *args, **kwargs):
        # Check if user is authenticated
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to create farmer'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to update farmer'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to delete farmer'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().destroy(request, *args, **kwargs)


class FarmViewSet(viewsets.ModelViewSet):
    """ViewSet for Farm CRUD operations."""
    queryset = Farm.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return FarmListSerializer
        return FarmSerializer

    def get_queryset(self):
        queryset = Farm.objects.select_related('farmer', 'farmer__user')
        
        # Filter by farmer if provided
        farmer_id = self.request.query_params.get('farmer')
        if farmer_id:
            queryset = queryset.filter(farmer_id=farmer_id)
        
        # Search functionality
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                models.Q(farm_name__icontains=search) |
                models.Q(soil_type__icontains=search) |
                models.Q(farmer__name__icontains=search)
            )
        
        # Filter by soil_type
        soil_type = self.request.query_params.get('soil_type')
        if soil_type:
            queryset = queryset.filter(soil_type=soil_type)
        
        # Filter by total_area range
        min_area = self.request.query_params.get('min_area')
        max_area = self.request.query_params.get('max_area')
        if min_area:
            queryset = queryset.filter(total_area__gte=min_area)
        if max_area:
            queryset = queryset.filter(total_area__lte=max_area)
        
        return queryset

    def create(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to create farm'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to update farm'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to delete farm'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().destroy(request, *args, **kwargs)


class CropViewSet(viewsets.ModelViewSet):
    """ViewSet for Crop CRUD operations."""
    queryset = Crop.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return CropListSerializer
        if self.action in ['update', 'partial_update']:
            # Check if only status is being updated
            return CropStatusUpdateSerializer
        return CropSerializer

    def get_queryset(self):
        queryset = Crop.objects.select_related('farm', 'farm__farmer', 'farm__farmer__user')
        
        # Filter by farm if provided
        farm_id = self.request.query_params.get('farm')
        if farm_id:
            queryset = queryset.filter(farm_id=farm_id)
        
        # Filter by status (Growing/Harvested)
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        
        # Search functionality
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                models.Q(crop_name__icontains=search) |
                models.Q(farm__farm_name__icontains=search) |
                models.Q(farm__farmer__name__icontains=search)
            )
        
        # Filter by sowing_date range
        sowing_after = self.request.query_params.get('sowing_after')
        sowing_before = self.request.query_params.get('sowing_before')
        if sowing_after:
            queryset = queryset.filter(sowing_date__gte=sowing_after)
        if sowing_before:
            queryset = queryset.filter(sowing_date__lte=sowing_before)
        
        return queryset

    @action(detail=True, methods=['patch'], permission_classes=[IsAuthenticated])
    def update_status(self, request, pk=None):
        """Update crop status (Growing/Harvested)."""
        crop = self.get_object()
        serializer = CropStatusUpdateSerializer(crop, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def create(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to create crop'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to update crop'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to delete crop'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().destroy(request, *args, **kwargs)


class HarvestRecordViewSet(viewsets.ModelViewSet):
    """ViewSet for HarvestRecord CRUD operations."""
    queryset = HarvestRecord.objects.all()
    permission_classes = [IsAuthenticatedOrReadOnly]
    
    def get_serializer_class(self):
        if self.action == 'list':
            return HarvestRecordListSerializer
        return HarvestRecordSerializer

    def get_queryset(self):
        queryset = HarvestRecord.objects.select_related(
            'crop', 
            'crop__farm', 
            'crop__farm__farmer',
            'crop__farm__farmer__user'
        )
        
        # Filter by crop if provided
        crop_id = self.request.query_params.get('crop')
        if crop_id:
            queryset = queryset.filter(crop_id=crop_id)
        
        # Filter by harvest_date range
        harvest_after = self.request.query_params.get('harvest_after')
        harvest_before = self.request.query_params.get('harvest_before')
        if harvest_after:
            queryset = queryset.filter(harvest_date__gte=harvest_after)
        if harvest_before:
            queryset = queryset.filter(harvest_date__lte=harvest_before)
        
        # Filter by yield_quantity range
        min_yield = self.request.query_params.get('min_yield')
        max_yield = self.request.query_params.get('max_yield')
        if min_yield:
            queryset = queryset.filter(yield_quantity__gte=min_yield)
        if max_yield:
            queryset = queryset.filter(yield_quantity__lte=max_yield)
        
        # Search functionality
        search = self.request.query_params.get('search')
        if search:
            queryset = queryset.filter(
                models.Q(crop__crop_name__icontains=search) |
                models.Q(crop__farm__farm_name__icontains=search)
            )
        
        return queryset

    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def crop_revenue(self, request):
        """Get total yield and revenue per crop."""
        # SECURITY: Require authentication to access crop revenue data
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to view crop revenue'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        crop_id = request.query_params.get('crop_id')
        if not crop_id:
            return Response(
                {'error': 'crop_id parameter is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        crop = get_object_or_404(Crop, id=crop_id)
        
        # Get all harvest records for this crop with aggregated data
        harvest_records = HarvestRecord.objects.filter(crop_id=crop_id).aggregate(
            total_yield=Coalesce(Sum('yield_quantity'), 0.0, output_field=DecimalField()),
            total_revenue=Coalesce(
                Sum(F('yield_quantity') * F('market_price_per_kg')), 
                0.0,
                output_field=DecimalField(max_digits=15, decimal_places=2)
            )
        )
        
        data = {
            'crop_id': crop.id,
            'crop_name': crop.crop_name,
            'farm_name': crop.farm.farm_name,
            'total_yield': harvest_records['total_yield'],
            'total_revenue': harvest_records['total_revenue']
        }
        
        serializer = CropRevenueSerializer(data)
        return Response(serializer.data)

    def create(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to create harvest record'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().create(request, *args, **kwargs)

    def update(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to update harvest record'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().update(request, *args, **kwargs)

    def destroy(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to delete harvest record'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return super().destroy(request, *args, **kwargs)


class DashboardViewSet(viewsets.ViewSet):
    """ViewSet for dashboard statistics."""
    permission_classes = [IsAuthenticatedOrReadOnly]
    serializer_class = DashboardSerializer
    
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def dashboard(self, request):
        """Get dashboard statistics with aggregated data."""
        # SECURITY: Require authentication to view dashboard
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required to view dashboard'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        # Total Farmers
        total_farmers = Farmer.objects.count()
        
        # Total Farms
        total_farms = Farm.objects.count()
        
        # Total Crops
        total_crops = Crop.objects.count()
        
        # Total Harvested Yield (from all harvest records)
        total_harvested_yield = HarvestRecord.objects.aggregate(
            total=Coalesce(Sum('yield_quantity'), 0.0, output_field=DecimalField())
        )['total']
        
        # Total Revenue (sum of yield_quantity * market_price_per_kg)
        total_revenue = HarvestRecord.objects.aggregate(
            total=Coalesce(
                Sum(F('yield_quantity') * F('market_price_per_kg')), 
                0.0,
                output_field=DecimalField(max_digits=15, decimal_places=2)
            )
        )['total']
        
        data = {
            'total_farmers': total_farmers,
            'total_farms': total_farms,
            'total_crops': total_crops,
            'total_harvested_yield': total_harvested_yield,
            'total_revenue': total_revenue
        }
        
        serializer = DashboardSerializer(data)
        return Response(serializer.data)


class UserRegistrationView(generics.CreateAPIView):
    """View for user registration."""
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]
    throttle_classes = [AnonRateThrottle]  # Rate limit registration to prevent brute force
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            'message': 'User registered successfully',
            'user_id': user.id,
            'username': user.username
        }, status=status.HTTP_201_CREATED)
