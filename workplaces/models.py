from django.db import models
# from staff.models import CustomUser


class WorkStation(models.Model):
    group_number = models.PositiveIntegerField()
    post_number = models.PositiveIntegerField()
    employee = models.OneToOneField(
        'staff.CustomUser',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
       related_name='employee_workstation',
    )

    class Meta:
        unique_together = ['group_number', 'post_number']

    def __str__(self):
        return f"Group {self.group_number}, Post {self.post_number}"
