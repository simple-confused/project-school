from django.db import models


class Guard(models.Model):
    """
    Guard profile for school security staff. Guards belong to a school
    and can be linked to a user account (linked_guard on User).
    """

    school = models.ForeignKey(
        'School',
        on_delete=models.CASCADE,
        related_name='guards'
    )

    name = models.CharField(max_length=200)
    mobile = models.CharField(max_length=20, blank=True, default='')
    shift = models.CharField(max_length=50, blank=True, default='')
    employee_id = models.CharField(max_length=50, blank=True, null=True)
    profile_picture = models.ImageField(
        upload_to='profiles/guards/',
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'guard'
        ordering = ['name']
        verbose_name = 'Guard'
        verbose_name_plural = 'Guards'

    def __str__(self):
        return f"{self.name} ({self.school.name})"


class Visitor(models.Model):
    """
    Visitor model to track daily visitors managed by guards.
    """

    school = models.ForeignKey(
        'School',
        on_delete=models.CASCADE,
        related_name='visitors'
    )
    guard = models.ForeignKey(
        'Guard',
        on_delete=models.SET_NULL,
        related_name='managed_visitors',
        null=True,
        blank=True
    )

    name = models.CharField(max_length=200)
    contact_no = models.CharField(max_length=30, blank=True, default='')
    purpose = models.CharField(max_length=250, blank=True, default='')
    id_proof = models.CharField(max_length=250, blank=True, default='')
    vehicle_no = models.CharField(max_length=50, blank=True, default='')
    date = models.DateField()
    time_in = models.TimeField(null=True, blank=True)
    time_out = models.TimeField(null=True, blank=True)
    notes = models.TextField(blank=True, default='')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'visitor'
        ordering = ['-date', 'time_in']
        verbose_name = 'Visitor'
        verbose_name_plural = 'Visitors'

    def __str__(self):
        return f"{self.name} ({self.date}) - {self.school.name}"
