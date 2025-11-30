from django.db import models
from django.core.cache import cache


class SystemSettings(models.Model):
    """
    System-wide settings that can be configured by superuser.
    Uses singleton pattern - only one instance exists.
    """
    
    # Subscription settings
    monthly_subscription_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=299.00,
        help_text="Monthly subscription amount in INR"
    )
    trial_period_days = models.IntegerField(
        default=7,
        help_text="Number of days for free trial"
    )
    
    # Payment settings
    payment_qr_code = models.ImageField(
        upload_to='payment/',
        null=True,
        blank=True,
        help_text="QR code for payment"
    )
    payment_upi_id = models.CharField(
        max_length=100,
        blank=True,
        help_text="UPI ID for payments"
    )
    
    # Contact settings
    support_email = models.EmailField(
        default='mohinderpunia82@gmail.com',
        help_text="Support email for schools"
    )
    support_mobile = models.CharField(
        max_length=15,
        default='+91 95182 33053',
        help_text="Support mobile number"
    )
    support_address = models.TextField(
        default='Pal Nagar, Kachwa Road, Karnal, Haryana (India)',
        help_text="Support office address"
    )
    
    # Tutorial video
    tutorial_video = models.FileField(
        upload_to='tutorial/',
        null=True,
        blank=True,
        help_text="Tutorial video file"
    )
    
    # Metadata
    updated_at = models.DateTimeField(auto_now=True)
    updated_by = models.ForeignKey(
        'User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='settings_updates'
    )
    
    class Meta:
        db_table = 'system_settings'
        verbose_name = 'System Settings'
        verbose_name_plural = 'System Settings'
    
    def __str__(self):
        return "System Settings"
    
    def save(self, *args, **kwargs):
        # Ensure only one instance exists (singleton pattern)
        if not self.pk and SystemSettings.objects.exists():
            # Update the existing instance instead of creating a new one
            existing = SystemSettings.objects.first()
            self.pk = existing.pk
        
        super().save(*args, **kwargs)
        
        # Clear cache when settings are updated
        cache.delete('system_settings')
    
    @classmethod
    def get_settings(cls):
        """Get or create system settings (cached)"""
        settings = cache.get('system_settings')
        if settings is None:
            settings, _ = cls.objects.get_or_create(pk=1)
            cache.set('system_settings', settings, 3600)  # Cache for 1 hour
        return settings
    
    @classmethod
    def get_subscription_amount(cls):
        """Quick access to subscription amount"""
        return cls.get_settings().monthly_subscription_amount
    
    @classmethod
    def get_trial_days(cls):
        """Quick access to trial period days"""
        return cls.get_settings().trial_period_days
