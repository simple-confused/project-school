from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    SchoolRegistrationView,
    LoginView,
    LogoutView,
    UserProfileView,
    SuperUserDashboardView,
    SchoolAdminDashboardView,
    StaffDashboardView,
    StudentDashboardView,
    SchoolViewSet,
    ClassRoomViewSet,
    StudentViewSet,
    StaffViewSet,
    FeeRecordViewSet,
    SalaryRecordViewSet,
    AttendanceViewSet,
    GuardViewSet,
    VisitorViewSet,
)
from .views.settings_views import SystemSettingsView

app_name = 'school'

# Router for ViewSets
router = DefaultRouter()
router.register(r'schools', SchoolViewSet, basename='school')
router.register(r'classrooms', ClassRoomViewSet, basename='classroom')
router.register(r'students', StudentViewSet, basename='student')
router.register(r'staff', StaffViewSet, basename='staff')
router.register(r'fee-records', FeeRecordViewSet, basename='feerecord')
router.register(r'salary-records', SalaryRecordViewSet, basename='salaryrecord')
router.register(r'attendance', AttendanceViewSet, basename='attendance')
router.register(r'guards', GuardViewSet, basename='guard')
router.register(r'visitors', VisitorViewSet, basename='visitor')

urlpatterns = [
    # Authentication endpoints
    path('auth/register-school/', SchoolRegistrationView.as_view(), name='register-school'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/profile/', UserProfileView.as_view(), name='profile'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    
    # Dashboard endpoints (role-based)
    path('dashboard/superuser/', SuperUserDashboardView.as_view(), name='dashboard-superuser'),
    path('dashboard/school-admin/', SchoolAdminDashboardView.as_view(), name='dashboard-school-admin'),
    path('dashboard/staff/', StaffDashboardView.as_view(), name='dashboard-staff'),
    path('dashboard/student/', StudentDashboardView.as_view(), name='dashboard-student'),
    
    # System settings endpoint (handles media uploads too)
    path('settings/', SystemSettingsView.as_view(), name='system-settings'),
    
    # Include router URLs
    path('', include(router.urls)),
]