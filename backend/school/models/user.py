from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """
    Custom User model for multi-school system with role-based access.
    Supports: superuser, school_admin, staff, student
    """
    
    ROLE_CHOICES = [
        ('superuser', 'Superuser'),
        ('school_admin', 'School Admin'),
        ('staff', 'Staff'),
        ('student', 'Student'),
        ('guard', 'Guard'),
    ]
    
    # Link to school (nullable for superuser)
    school = models.ForeignKey(
        'School',
        on_delete=models.CASCADE,
        related_name='users',
        null=True,
        blank=True,
        help_text="The school this user belongs to (null for superuser)"
    )
    
    # Role field
    role = models.CharField(
        max_length=20,
        choices=ROLE_CHOICES,
        default='school_admin'
    )
    
    # Links to Staff/Student models (for login access)
    linked_staff = models.OneToOneField(
        'Staff',
        on_delete=models.CASCADE,
        related_name='user_account',
        null=True,
        blank=True,
        help_text="Linked staff member for staff role"
    )
    
    linked_student = models.OneToOneField(
        'Student',
        on_delete=models.CASCADE,
        related_name='user_account',
        null=True,
        blank=True,
        help_text="Linked student for student role"
    )

    linked_guard = models.OneToOneField(
        'Guard',
        on_delete=models.CASCADE,
        related_name='user_account',
        null=True,
        blank=True,
        help_text="Linked guard profile for guard role"
    )
    
    class Meta:
        db_table = 'users'
        ordering = ['-date_joined']
        verbose_name = 'User'
        verbose_name_plural = 'Users'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def save(self, *args, **kwargs):
        # Auto-set superuser role for Django superusers
        if self.is_superuser:
            self.role = 'superuser'
            self.school = None
        super().save(*args, **kwargs)

    @property
    def is_school_admin(self):
        return self.role == 'school_admin'

    @property
    def is_staff_user(self):
        return self.role == 'staff'

    @property
    def is_guard_user(self):
        return self.role == 'guard'

    @property
    def is_student_user(self):
        return self.role == 'student'

    @property
    def has_active_subscription(self):
        """Check if user's school has active subscription"""
        if self.is_superuser or not self.school:
            return True
        return self.school.is_subscription_active
