from django.db import models


class Staff(models.Model):
    """
    Staff model with employment and salary details.
    Staff have view-only login access to view and download their salary slips.
    """
    
    EMPLOYMENT_STATUS_CHOICES = [
        ('active', 'Active'),
        ('resigned', 'Resigned'),
    ]
    
    # School relationship
    school = models.ForeignKey(
        'School',
        on_delete=models.CASCADE,
        related_name='staff_members'
    )
    
    # Basic information
    name = models.CharField(max_length=200)
    designation = models.CharField(
        max_length=100,
        help_text="Job title/position (e.g., Teacher, Principal, Admin)"
    )
    qualifications = models.TextField(
        help_text="Educational qualifications and certifications"
    )
    
    # Contact information
    mobile = models.CharField(max_length=15)
    
    # Employment details
    joining_date = models.DateField()
    employment_status = models.CharField(
        max_length=10,
        choices=EMPLOYMENT_STATUS_CHOICES,
        default='active'
    )
    
    # Salary information
    monthly_salary = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Base monthly salary amount"
    )
    
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Annual (yearly) salary amount for this staff member"
    )

    # Profile picture
    profile_picture = models.ImageField(
        upload_to='profiles/staff/',
        null=True,
        blank=True,
        help_text='Optional profile picture for the staff member (max 5MB)'
    )
    
    # Bank details for salary transfer
    bank_account_no = models.CharField(
        max_length=50,
        blank=True,
        default=''
    )
    bank_name = models.CharField(
        max_length=100,
        blank=True,
        default=''
    )
    ifsc_code = models.CharField(
        max_length=11,
        blank=True,
        default='',
        help_text="IFSC code for Indian banks"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'staff'
        ordering = ['name']
        verbose_name = 'Staff Member'
        verbose_name_plural = 'Staff Members'
        indexes = [
            models.Index(fields=['school', 'employment_status']),
        ]

    def __str__(self):
        return f"{self.name} - {self.designation} ({self.school.name})"

    @property
    def years_of_service(self):
        """Calculate years of service"""
        from django.utils import timezone
        today = timezone.now().date()
        delta = today - self.joining_date
        return delta.days // 365
    
    @property
    def has_user_account(self):
        """Check if staff has a linked user account"""
        return hasattr(self, 'user_account') and self.user_account is not None
