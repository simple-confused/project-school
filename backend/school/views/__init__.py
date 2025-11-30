from .auth_views import (
    SchoolRegistrationView,
    LoginView,
    LogoutView,
    UserProfileView,
)
from .dashboard_views import (
    SuperUserDashboardView,
    SchoolAdminDashboardView,
    StaffDashboardView,
    StudentDashboardView,
)
from .school_viewset import SchoolViewSet
from .classroom_viewset import ClassRoomViewSet
from .student_viewset import StudentViewSet
from .staff_viewset import StaffViewSet
from .fee_record_viewset import FeeRecordViewSet
from .salary_record_viewset import SalaryRecordViewSet
from .attendance_viewset import AttendanceViewSet
from .guard_viewset import GuardViewSet
from .visitor_viewset import VisitorViewSet

__all__ = [
    'SchoolRegistrationView',
    'LoginView',
    'LogoutView',
    'UserProfileView',
    'SuperUserDashboardView',
    'SchoolAdminDashboardView',
    'StaffDashboardView',
    'StudentDashboardView',
    'SchoolViewSet',
    'ClassRoomViewSet',
    'StudentViewSet',
    'StaffViewSet',
    'FeeRecordViewSet',
    'SalaryRecordViewSet',
    'AttendanceViewSet',
    'GuardViewSet',
    'VisitorViewSet',
]
