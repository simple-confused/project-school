from django.db import models


class School(models.Model):
    """
    School model representing each institution in the multi-school system.
    Subscription and payment tracking managed here.
    """
    name = models.CharField(max_length=255, unique=True)
    mobile = models.CharField(max_length=15)
    email = models.EmailField(max_length=255, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    logo = models.ImageField(upload_to='school_logos/', null=True, blank=True)
    
    # Subscription management
    subscription_start = models.DateField(null=True, blank=True)
    subscription_end = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=False)  # Inactive by default, no trial
    
    # Payment tracking (manual)
    payment_amount = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        null=True, 
        blank=True,
        help_text="Last payment amount received"
    )
    last_payment_date = models.DateField(null=True, blank=True)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'schools'
        ordering = ['-created_at']
        verbose_name = 'School'
        verbose_name_plural = 'Schools'

    def __str__(self):
        return self.name

    @property
    def is_subscription_active(self):
        """Check if subscription is currently active and not expired"""
        if not self.active or not self.subscription_end:
            return False
        
        from django.utils import timezone
        return timezone.now().date() <= self.subscription_end

    @property
    def days_until_expiry(self):
        """Calculate days remaining until subscription expires"""
        if not self.subscription_end:
            return None
        
        from django.utils import timezone
        delta = self.subscription_end - timezone.now().date()
        return delta.days if delta.days > 0 else 0
