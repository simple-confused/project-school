import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser

from ..models import SystemSettings
from ..serializers.model_serializers import SystemSettingsSerializer
from ..permissions import IsSuperUser

logger = logging.getLogger('school.settings')


class SystemSettingsView(APIView):
    """
    GET: Retrieve system settings (public access)
    PUT/PATCH: Update system settings (superuser only)
    """
    parser_classes = [MultiPartParser, FormParser]
    
    def get_permissions(self):
        """Allow public GET, require superuser for PUT/PATCH"""
        if self.request.method == 'GET':
            return [AllowAny()]
        return [IsSuperUser()]
    
    def get(self, request):
        """Get system settings - public access for pricing info"""
        settings = SystemSettings.get_settings()
        serializer = SystemSettingsSerializer(settings, context={'request': request})
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    def put(self, request):
        """Update system settings - superuser only"""
        settings = SystemSettings.get_settings()
        serializer = SystemSettingsSerializer(
            settings,
            data=request.data,
            partial=False,
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save(updated_by=request.user)
            
            logger.info(
                f"System settings updated by {request.user.username} | "
                f"Subscription amount: {serializer.data['monthly_subscription_amount']} | "
                f"Trial days: {serializer.data['trial_period_days']}"
            )
            
            return Response({
                'message': 'System settings updated successfully',
                'data': serializer.data
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def patch(self, request):
        """Partially update system settings - superuser only"""
        settings = SystemSettings.get_settings()
        serializer = SystemSettingsSerializer(
            settings,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        
        if serializer.is_valid():
            serializer.save(updated_by=request.user)
            
            logger.info(
                f"System settings partially updated by {request.user.username}"
            )
            
            return Response({
                'message': 'System settings updated successfully',
                'data': serializer.data
            }, status=status.HTTP_200_OK)
        
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
