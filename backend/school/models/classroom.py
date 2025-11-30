from django.db import models


class ClassRoom(models.Model):
    """
    ClassRoom model representing class-section combinations.
    Each class-section (e.g., "Class 10-A", "Class 10-B") is a separate entry.
    """
    school = models.ForeignKey(
        'School',
        on_delete=models.CASCADE,
        related_name='classrooms'
    )
    
    name = models.CharField(
        max_length=100,
        help_text="Full class name (e.g., 'Class 10-A', 'Class 10-B')"
    )
    
    section = models.CharField(
        max_length=10,
        help_text="Section identifier (e.g., 'A', 'B', 'C')"
    )
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'classrooms'
        ordering = ['name', 'section']
        unique_together = [['school', 'name', 'section']]
        verbose_name = 'Class Room'
        verbose_name_plural = 'Class Rooms'
        indexes = [
            models.Index(fields=['school', 'name']),
        ]

    def __str__(self):
        return f"{self.name} - {self.section} ({self.school.name})"

    @property
    def student_count(self):
        """Get total number of active students in this classroom"""
        return self.students.filter(enrollment_status='active').count()
