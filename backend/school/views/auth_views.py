import logging
from rest_framework import status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import logout

from ..serializers import (
    SchoolRegistrationSerializer,
    LoginSerializer,
    UserDetailSerializer,
)
from ..models import SystemSettings

# Initialize loggers
logger_auth = logging.getLogger('school.auth')
logger_security = logging.getLogger('school.security')
logger_errors = logging.getLogger('school.errors')


class SchoolRegistrationView(APIView):
    """
    POST /api/v1/auth/register-school/
    Register a new school with school_admin user.
    School starts inactive (no trial period).
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = SchoolRegistrationSerializer(data=request.data)
        
        if serializer.is_valid():
            try:
                result = serializer.save()
                user = result['user']
                school = result['school']
                
                # Generate JWT tokens
                refresh = RefreshToken.for_user(user)
                
                # Get system settings for dynamic values
                settings = SystemSettings.get_settings()
                
                logger_auth.info(
                    f"New school registered: {school.name} (ID: {school.id}) | "
                    f"Admin user: {user.username} (ID: {user.id}) | "
                    f"Trial period: {settings.trial_period_days} days | IP: {request.META.get('REMOTE_ADDR')}"
                )
                
                return Response({
                    'message': f'School registered successfully! You have a {settings.trial_period_days}-day free trial.',
                    'trial_days': settings.trial_period_days,
                    'subscription_amount': float(settings.monthly_subscription_amount),
                    'user': {
                        'id': user.id,
                        'username': user.username,
                        'email': user.email,
                        'role': user.role,
                    },
                    'school': {
                        'id': school.id,
                        'name': school.name,
                        'active': school.active,
                        'subscription_active': school.is_subscription_active,
                        'subscription_start': school.subscription_start,
                        'subscription_end': school.subscription_end,
                    },
                    'tokens': {
                        'refresh': str(refresh),
                        'access': str(refresh.access_token),
                    },
                }, status=status.HTTP_201_CREATED)
            except Exception as e:
                logger_errors.error(
                    f"School registration failed | Error: {str(e)} | IP: {request.META.get('REMOTE_ADDR')}",
                    exc_info=True
                )
                return Response({
                    'error': 'Registration failed. Please try again.'
                }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        logger_security.warning(
            f"School registration attempt with invalid data | Errors: {serializer.errors} | IP: {request.META.get('REMOTE_ADDR')}"
        )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LoginView(APIView):
    """
    POST /api/v1/auth/login/
    Login for all user types (superuser, school_admin, staff, student).
    Returns JWT tokens and role-based user data.
    """
    permission_classes = [AllowAny]
    
    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        
        if serializer.is_valid():
            user = serializer.validated_data['user']
            
            # Generate JWT tokens
            refresh = RefreshToken.for_user(user)
            
            # Check subscription status
            subscription_status = "N/A"
            if user.school:
                subscription_status = "Active" if user.school.is_subscription_active else "Inactive"
            
            logger_auth.info(
                f"User login successful | User: {user.username} (ID: {user.id}) | "
                f"Role: {user.role} | School: {user.school.name if user.school else 'Superuser'} | "
                f"Subscription: {subscription_status} | IP: {request.META.get('REMOTE_ADDR')}"
            )
            
            # Prepare response based on role
            response_data = {
                'message': 'Login successful',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'role': user.role,
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                },
            }
            
            # Add school info for non-superuser
            if user.school:
                response_data['school'] = {
                    'id': user.school.id,
                    'name': user.school.name,
                    'active': user.school.active,
                    'subscription_active': user.school.is_subscription_active,
                    'subscription_end': user.school.subscription_end,
                }
            
            # Add linked data for staff/student
            if user.role == 'staff' and user.linked_staff:
                response_data['staff_id'] = user.linked_staff.id
            
            if user.role == 'student' and user.linked_student:
                response_data['student_id'] = user.linked_student.id
            
            return Response(response_data, status=status.HTTP_200_OK)
        
        logger_security.warning(
            f"Login attempt with invalid credentials | Username: {request.data.get('username')} | IP: {request.META.get('REMOTE_ADDR')}"
        )
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class LogoutView(APIView):
    """
    POST /api/v1/auth/logout/
    Logout current user (optional blacklist token in production).
    """
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            # Optional: Blacklist refresh token if using simplejwt blacklist
            refresh_token = request.data.get("refresh")
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            
            user = request.user
            logger_auth.info(
                f"User logout successful | User: {user.username} (ID: {user.id}) | "
                f"Role: {user.role} | IP: {request.META.get('REMOTE_ADDR')}"
            )
            
            logout(request)
            return Response({
                'message': 'Logged out successfully'
            }, status=status.HTTP_200_OK)
        except Exception as e:
            logger_errors.error(
                f"Logout failed | User: {request.user.username if request.user.is_authenticated else 'Anonymous'} | "
                f"Error: {str(e)} | IP: {request.META.get('REMOTE_ADDR')}",
                exc_info=True
            )
            return Response({
                'error': str(e)
            }, status=status.HTTP_400_BAD_REQUEST)


class UserProfileView(APIView):
    """
    GET /api/v1/auth/profile/
    Get current user profile with detailed information.
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        from datetime import datetime
        from django.utils import timezone
        
        serializer = UserDetailSerializer(request.user, context={'request': request})
        response_data = serializer.data
        
        # Add subscription status for school admins
        if request.user.role == 'school_admin' and request.user.school:
            school = request.user.school
            today = timezone.now().date()
            
            # Get system settings for dynamic subscription amount
            settings = SystemSettings.get_settings()
            
            # Calculate days remaining
            days_remaining = 0
            if school.subscription_end:
                time_diff = school.subscription_end - today
                days_remaining = max(0, time_diff.days)
            
            response_data['subscription_status'] = {
                'active': school.is_subscription_active,
                'subscription_start': school.subscription_start,
                'subscription_end': school.subscription_end,
                'days_remaining': days_remaining,
                'needs_payment': days_remaining <= 7 and days_remaining >= 0,
                'subscription_amount': float(settings.monthly_subscription_amount),
            }
        
        return Response(response_data, status=status.HTTP_200_OK)
