from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class FeeRecord(models.Model):
    """
    Monthly fee record for students with detailed fee breakdown.
    Supports multiple fee components (tuition, transport, library, etc.)
    """
    
    PAYMENT_MODE_CHOICES = [
        ('cash', 'Cash'),
        ('bank_transfer', 'Bank Transfer'),
        ('cheque', 'Cheque'),
        ('online', 'Online Payment'),
        ('upi', 'UPI'),
    ]
    
    MONTH_CHOICES = [
        (1, 'January'), (2, 'February'), (3, 'March'), (4, 'April'),
        (5, 'May'), (6, 'June'), (7, 'July'), (8, 'August'),
        (9, 'September'), (10, 'October'), (11, 'November'), (12, 'December'),
    ]
    
    # Relationships
    school = models.ForeignKey(
        'School',
        on_delete=models.CASCADE,
        related_name='fee_records'
    )
    
    student = models.ForeignKey(
        'Student',
        on_delete=models.CASCADE,
        related_name='fee_records'
    )
    
    # Time period
    month = models.IntegerField(choices=MONTH_CHOICES)
    year = models.IntegerField()
    academic_year = models.CharField(
        max_length=20,
        help_text="Academic year (e.g., '2024-2025')"
    )
    
    # Fee breakdown (stored as JSON)
    fee_components = models.JSONField(
        default=dict,
        help_text="JSON object with fee breakdown: {tuition: 5000, transport: 1000, library: 500, etc.}"
    )
    
    # Total and adjustments
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    
    late_fee = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    
    discount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))]
    )
    
    # Payment status
    paid = models.BooleanField(default=False)
    paid_on = models.DateField(null=True, blank=True)
    payment_mode = models.CharField(
        max_length=20,
        choices=PAYMENT_MODE_CHOICES,
        blank=True,
        default=''
    )
    
    # Additional notes
    notes = models.TextField(blank=True, default='')
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'fee_records'
        ordering = ['-year', '-month']
        unique_together = [['school', 'student', 'month', 'year']]
        verbose_name = 'Fee Record'
        verbose_name_plural = 'Fee Records'
        indexes = [
            models.Index(fields=['school', 'year', 'month']),
            models.Index(fields=['student', 'paid']),
        ]

    def __str__(self):
        month_name = dict(self.MONTH_CHOICES).get(self.month, self.month)
        return f"{self.student.full_name} - {month_name} {self.year}"

    @property
    def final_amount(self):
        """Calculate final amount after late fee and discount"""
        return self.total_amount + self.late_fee - self.discount

    @property
    def is_overdue(self):
        """Check if payment is overdue (unpaid and month has passed)"""
        if self.paid:
            return False
        
        from django.utils import timezone
        today = timezone.now().date()
        return (self.year < today.year) or (
            self.year == today.year and self.month < today.month
        )

    def save(self, *args, **kwargs):
        # Auto-calculate total_amount from fee_components if not set
        if not self.total_amount and self.fee_components:
            self.total_amount = sum(
                Decimal(str(v)) for v in self.fee_components.values() if v
            )
        super().save(*args, **kwargs)
