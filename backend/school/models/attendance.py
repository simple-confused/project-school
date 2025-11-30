from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Attendance(models.Model):
    """
    Attendance tracking for both staff and students.
    - Staff: Supports overtime and hours worked for salary calculation
    - Students: Daily attendance tracking for academic records
    """
    
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('leave', 'Leave'),
        ('half_day', 'Half Day'),
        ('overtime', 'Overtime'),  # Only for staff
    ]
    
    # Relationships
    school = models.ForeignKey(
        'School',
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    
    # Either staff or student (one must be set)
    staff = models.ForeignKey(
        'Staff',
        on_delete=models.CASCADE,
        related_name='attendance_records',
        null=True,
        blank=True
    )
    
    student = models.ForeignKey(
        'Student',
        on_delete=models.CASCADE,
        related_name='attendance_records',
        null=True,
        blank=True
    )
    
    # Attendance details
    date = models.DateField()
    status = models.CharField(
        max_length=15,
        choices=STATUS_CHOICES,
        default='present'
    )
    
    # Overtime tracking (only for staff)
    hours_worked = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        null=True,
        blank=True,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Total hours worked (used for staff overtime calculation)"
    )
    
    # Additional notes
    notes = models.TextField(
        blank=True,
        default='',
        help_text="Reason for leave/absence or other notes"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'attendance'
        ordering = ['-date']
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'
        indexes = [
            models.Index(fields=['school', 'date']),
            models.Index(fields=['staff', 'date']),
            models.Index(fields=['student', 'date']),
            models.Index(fields=['date', 'status']),
        ]
        constraints = [
            models.CheckConstraint(
                check=(
                    models.Q(staff__isnull=False, student__isnull=True) |
                    models.Q(staff__isnull=True, student__isnull=False)
                ),
                name='attendance_staff_or_student'
            ),
            models.UniqueConstraint(
                fields=['school', 'staff', 'date'],
                condition=models.Q(staff__isnull=False),
                name='unique_staff_attendance'
            ),
            models.UniqueConstraint(
                fields=['school', 'student', 'date'],
                condition=models.Q(student__isnull=False),
                name='unique_student_attendance'
            ),
        ]

    def __str__(self):
        if self.staff:
            return f"Staff: {self.staff.name} - {self.date} ({self.get_status_display()})"
        elif self.student:
            return f"Student: {self.student.first_name} {self.student.last_name} - {self.date} ({self.get_status_display()})"
        return f"Attendance - {self.date}"

    def clean(self):
        """Validate that either staff or student is set, but not both"""
        from django.core.exceptions import ValidationError
        
        if not self.staff and not self.student:
            raise ValidationError("Either staff or student must be specified")
        
        if self.staff and self.student:
            raise ValidationError("Cannot specify both staff and student")
        
        # Overtime only valid for staff
        if self.student and self.status == 'overtime':
            raise ValidationError("Overtime status is only valid for staff attendance")
        
        if self.student and self.hours_worked:
            raise ValidationError("Hours worked is only applicable for staff attendance")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    @property
    def is_staff_attendance(self):
        """Check if this is a staff attendance record"""
        return self.staff is not None

    @property
    def is_student_attendance(self):
        """Check if this is a student attendance record"""
        return self.student is not None

    @property
    def is_overtime(self):
        """Check if this is an overtime day (staff only)"""
        return self.status == 'overtime' and self.is_staff_attendance

    @property
    def is_present(self):
        """Check if person was present (including half day and overtime)"""
        return self.status in ['present', 'half_day', 'overtime']

    @staticmethod
    def get_staff_monthly_summary(staff, month, year):
        """
        Get attendance summary for a staff member for a specific month.
        Returns: dict with counts of each status type.
        """
        records = Attendance.objects.filter(
            staff=staff,
            date__month=month,
            date__year=year
        )
        
        summary = {
            'total_days': records.count(),
            'present': records.filter(status='present').count(),
            'absent': records.filter(status='absent').count(),
            'leave': records.filter(status='leave').count(),
            'half_day': records.filter(status='half_day').count(),
            'overtime': records.filter(status='overtime').count(),
        }
        
        # Calculate total working days (present + half_day + overtime)
        summary['working_days'] = (
            summary['present'] + 
            summary['half_day'] + 
            summary['overtime']
        )
        
        return summary

    @staticmethod
    def get_student_monthly_summary(student, month, year):
        """
        Get attendance summary for a student for a specific month.
        Returns: dict with counts of each status type.
        """
        records = Attendance.objects.filter(
            student=student,
            date__month=month,
            date__year=year
        )
        
        summary = {
            'total_days': records.count(),
            'present': records.filter(status='present').count(),
            'absent': records.filter(status='absent').count(),
            'leave': records.filter(status='leave').count(),
            'half_day': records.filter(status='half_day').count(),
        }
        
        # Calculate attendance percentage
        if summary['total_days'] > 0:
            summary['attendance_percentage'] = round(
                (summary['present'] + summary['half_day'] * 0.5) / summary['total_days'] * 100,
                2
            )
        else:
            summary['attendance_percentage'] = 0.0
        
        return summary
    
    @staticmethod
    def get_monthly_summary(staff=None, student=None, month=None, year=None):
        """
        Unified method to get attendance summary for either staff or student.
        Maintains backward compatibility.
        """
        if staff:
            return Attendance.get_staff_monthly_summary(staff, month, year)
        elif student:
            return Attendance.get_student_monthly_summary(student, month, year)
        else:
            raise ValueError("Either staff or student must be provided")
