from rest_framework import permissions


class IsSubscriptionActive(permissions.BasePermission):
    """
    Permission to check if user's school has active subscription.
    Superusers bypass this check.
    """
    message = "Your school subscription has expired. Please contact the administrator to renew."
    
    def has_permission(self, request, view):
        # Superusers always have access
        if request.user.is_superuser:
            return True
        
        # Check if user has a school and subscription is active
        if request.user.school:
            return request.user.school.is_subscription_active
        
        # Users without a school (shouldn't happen) are denied
        return False


class IsSuperUser(permissions.BasePermission):
    """Permission for superuser only"""
    message = "Only superusers can access this resource."
    
    def has_permission(self, request, view):
        return request.user and request.user.is_superuser


class IsSchoolAdmin(permissions.BasePermission):
    """Permission for school_admin role"""
    message = "Only school administrators can access this resource."
    
    def has_permission(self, request, view):
        return request.user and request.user.role == 'school_admin'


class IsStaffUser(permissions.BasePermission):
    """Permission for staff role"""
    message = "Only staff members can access this resource."
    
    def has_permission(self, request, view):
        return request.user and request.user.role == 'staff'


class IsStudentUser(permissions.BasePermission):
    """Permission for student role"""
    message = "Only students can access this resource."
    
    def has_permission(self, request, view):
        return request.user and request.user.role == 'student'


class IsGuardUser(permissions.BasePermission):
    """Permission for guard role"""
    message = "Only guards can access this resource."

    def has_permission(self, request, view):
        return request.user and request.user.role == 'guard'


class IsGuardOrSchoolAdmin(permissions.BasePermission):
    """Allow access if user is a guard or a school admin (superuser bypass)."""
    message = "Only school administrators or guards can perform this action."

    def has_permission(self, request, view):
        if request.user.is_superuser:
            return True
        return request.user and (request.user.role == 'guard' or request.user.role == 'school_admin')


class IsSchoolAdminOrReadOnly(permissions.BasePermission):
    """
    Allow school_admin full access, others read-only
    """
    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        return request.user and request.user.role == 'school_admin'


class IsSameSchool(permissions.BasePermission):
    """
    Check if user belongs to the same school as the object.
    For object-level permissions.
    """
    message = "You can only access data from your own school."
    
    def has_object_permission(self, request, view, obj):
        # Superusers can access all schools
        if request.user.is_superuser:
            return True
        
        # Check if object has school attribute
        if hasattr(obj, 'school'):
            return obj.school == request.user.school
        
        # If object is a school itself
        if obj.__class__.__name__ == 'School':
            return obj == request.user.school
        
        return False


class IsOwnData(permissions.BasePermission):
    """
    Staff can only view their own salary records.
    Students can only view their own fee records.
    """
    message = "You can only access your own data."
    
    def has_object_permission(self, request, view, obj):
        # Superusers and school_admins can access all
        if request.user.is_superuser or request.user.role == 'school_admin':
            return True
        
        # Staff accessing salary records
        if request.user.role == 'staff' and request.user.linked_staff:
            if hasattr(obj, 'staff'):
                return obj.staff == request.user.linked_staff
        
        # Students accessing fee records
        if request.user.role == 'student' and request.user.linked_student:
            if hasattr(obj, 'student'):
                return obj.student == request.user.linked_student
        
        return False
