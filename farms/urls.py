from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import FarmerViewSet, FarmViewSet, CropViewSet, HarvestRecordViewSet, DashboardViewSet, UserRegistrationView

router = DefaultRouter()
router.register(r'farmers', FarmerViewSet, basename='farmer')
router.register(r'farms', FarmViewSet, basename='farm')
router.register(r'crops', CropViewSet, basename='crop')
router.register(r'harvest-records', HarvestRecordViewSet, basename='harvestrecord')
router.register(r'dashboard', DashboardViewSet, basename='dashboard')

urlpatterns = [
    path('', include(router.urls)),
    path('register/', UserRegistrationView.as_view(), name='user-register'),
]
