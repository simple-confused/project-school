from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class SalaryRecord(models.Model):
    """
    Monthly salary record for staff with detailed breakdown.
    Supports base salary, allowances, deductions, and bonuses.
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
        related_name='salary_records'
    )
    
    staff = models.ForeignKey(
        'Staff',
        on_delete=models.CASCADE,
        related_name='salary_records'
    )
    
    # Time period
    month = models.IntegerField(choices=MONTH_CHOICES)
    year = models.IntegerField()
    
    # Salary components
    base_salary = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Base monthly salary"
    )
    
    allowances = models.JSONField(
        default=dict,
        help_text="JSON object with allowances: {hra: 5000, ta: 2000, da: 3000, etc.}"
    )
    
    deductions = models.JSONField(
        default=dict,
        help_text="JSON object with deductions: {pf: 1000, tax: 2000, advance: 500, etc.}"
    )
    
    bonuses = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal('0.00'),
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Performance bonuses or incentives"
    )
    
    # Net salary (auto-calculated)
    net_salary = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text="Final salary after allowances, deductions, and bonuses"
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
        db_table = 'salary_records'
        ordering = ['-year', '-month']
        unique_together = [['school', 'staff', 'month', 'year']]
        verbose_name = 'Salary Record'
        verbose_name_plural = 'Salary Records'
        indexes = [
            models.Index(fields=['school', 'year', 'month']),
            models.Index(fields=['staff', 'paid']),
        ]

    def __str__(self):
        month_name = dict(self.MONTH_CHOICES).get(self.month, self.month)
        return f"{self.staff.name} - {month_name} {self.year}"

    def calculate_net_salary(self):
        """Calculate net salary from base + allowances - deductions + bonuses"""
        total_allowances = sum(
            Decimal(str(v)) for v in self.allowances.values() if v
        )
        total_deductions = sum(
            Decimal(str(v)) for v in self.deductions.values() if v
        )
        
        return (
            self.base_salary + 
            total_allowances - 
            total_deductions + 
            self.bonuses
        )

    def save(self, *args, **kwargs):
        # Auto-calculate net_salary before saving
        self.net_salary = self.calculate_net_salary()
        super().save(*args, **kwargs)

    @property
    def total_allowances(self):
        """Get sum of all allowances"""
        return sum(Decimal(str(v)) for v in self.allowances.values() if v)

    @property
    def total_deductions(self):
        """Get sum of all deductions"""
        return sum(Decimal(str(v)) for v in self.deductions.values() if v)
