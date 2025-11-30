from django.db import models


class Student(models.Model):
    """
    Student model with comprehensive personal and enrollment details.
    Students have view-only login access to view and download fee receipts.
    """
    
    GENDER_CHOICES = [
        ('male', 'Male'),
        ('female', 'Female'),
        ('other', 'Other'),
    ]
    
    ENROLLMENT_STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
    ]
    
    # School and classroom relationship
    school = models.ForeignKey(
        'School',
        on_delete=models.CASCADE,
        related_name='students'
    )
    
    classroom = models.ForeignKey(
        'ClassRoom',
        on_delete=models.SET_NULL,
        related_name='students',
        null=True,
        blank=True
    )
    
    # Basic information
    admission_no = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        help_text="Unique admission number per school"
    )
    roll_number = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        help_text="Student roll number"
    )
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    dob = models.DateField(verbose_name="Date of Birth")
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    
    # Contact information
    mobile = models.CharField(max_length=15)
    address = models.TextField()
    
    # Parent/Guardian information
    parent_guardian_name = models.CharField(max_length=200)
    parent_guardian_contact = models.CharField(max_length=15)
    
    # Enrollment status
    enrollment_status = models.CharField(
        max_length=10,
        choices=ENROLLMENT_STATUS_CHOICES,
        default='active'
    )
    
    # Fee information
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Annual (yearly) fee amount for this student"
    )

    # Profile picture
    profile_picture = models.ImageField(
        upload_to='profiles/students/',
        null=True,
        blank=True,
        help_text='Optional profile picture for the student (max 5MB)'
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'students'
        ordering = ['first_name', 'last_name']
        verbose_name = 'Student'
        verbose_name_plural = 'Students'
        constraints = [
            models.UniqueConstraint(
                fields=['school', 'admission_no'],
                name='unique_admission_no_per_school',
                condition=models.Q(admission_no__isnull=False)
            ),
        ]
        indexes = [
            models.Index(fields=['school', 'enrollment_status']),
            models.Index(fields=['admission_no']),
            models.Index(fields=['roll_number']),
        ]

    def __str__(self):
        identifier = self.admission_no or self.roll_number or "No ID"
        return f"{self.first_name} {self.last_name} ({identifier})"
    
    def clean(self):
        """Validate that at least one of admission_no or roll_number is provided"""
        from django.core.exceptions import ValidationError
        
        if not self.admission_no and not self.roll_number:
            raise ValidationError({
                'admission_no': 'Either Admission Number or Roll Number must be provided.',
                'roll_number': 'Either Admission Number or Roll Number must be provided.'
            })
        
        # Check admission_no uniqueness per school if provided
        if self.admission_no:
            existing = Student.objects.filter(
                school=self.school,
                admission_no=self.admission_no
            ).exclude(pk=self.pk)
            
            if existing.exists():
                raise ValidationError({
                    'admission_no': 'A student with this admission number already exists in your school.'
                })

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    @property
    def age(self):
        """Calculate student's current age"""
        from django.utils import timezone
        today = timezone.now().date()
        return today.year - self.dob.year - (
            (today.month, today.day) < (self.dob.month, self.dob.day)
        )
    
    @property
    def has_user_account(self):
        """Check if student has a linked user account"""
        return hasattr(self, 'user_account') and self.user_account is not None
