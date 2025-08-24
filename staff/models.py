from django.db import models
from django.contrib.auth.models import AbstractUser
# from workplaces.models import WorkStation
from django.core.exceptions import ValidationError
from django.utils import timezone
import os
# from My_vector.workplaces.models import WorkStation


SKILL_CHOICES = [
    ('frontend', 'Frontend'),
    ('backend', 'Backend'),
    ('testing', 'Testing'),
    ('project_management', 'Project Management'),
]
GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other')
    ]
class CustomUser(AbstractUser):
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    middle_name = models.CharField(max_length=30, blank=True)
    date_of_hire = models.DateField(blank=True, null=True)
    workstation = models.ForeignKey(
        'workplaces.WorkStation',
        on_delete=models.SET_NULL,
        null=True, 
        blank=True,
        related_name='workstation_employee',
    )

    def clean(self):
        super().clean()
        if self.workstation:
            adjacent_stations = WorkStation.objects.filter(
                group_number=self.workstation.group_number,
                post_number__in=[self.workstation.post_number - 1, self.workstation.post_number + 1]
            )
            for station in adjacent_stations:
                employee = station.employee
                if (employee.has_skill('testing') and self.has_skill('backend')) or \
                        (employee.has_skill('backend') and self.has_skill('testing')):
                    raise ValidationError("Testers and developers cannot work at adjacent stations")

    def has_skill(self, skill_name):
        return self.skills.filter(name=skill_name).exists()

    def get_experience_days(self):
        if self.date_of_hire:
            return (timezone.now().date() - self.date_of_hire).days
        return 0

# class WorkStation:
#     pass

class Skill(models.Model):
    SKILL_TYPES = [
        ('frontend', 'Frontend'),
        ('backend', 'Backend'),
        ('testing', 'Testing'),
        ('project_management', 'Project Management')
    ]

    name = models.CharField(max_length=20, choices=SKILL_TYPES, unique=True)

    def __str__(self):
        return self.get_name_display()


class EmployeeSkill(models.Model):
    employee = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    level = models.IntegerField(choices=[(i, i) for i in range(1, 11)])

    class Meta:
        unique_together = ['employee', 'skill']


class Image(models.Model):
    employee = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='employee_images/')
    order = models.PositiveIntegerField(default=0)

    def delete(self, *args, **kwargs):
        # Delete file from disk
        self.image.delete(save=False)
        super().delete(*args, **kwargs)
