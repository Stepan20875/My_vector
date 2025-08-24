1. # Создание проекта
django-admin startproject My_vector

# Войти в проект

cd My_vector

2. # Запустить терминал. Установка Django
bash
pip install django
python -m venv venv
.\venv\Scripts\activate #. # Актвация вертуальной среды
# pip install django==4.2.5 django-crispy-forms==1.14.3 django-tinymce4-lite==1.1.2
pip install django django-crispy-forms django-tinymce
pip freeze > requirements.txt

# Структура проекта

My_vector/
├── My_vector/
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── staff/
│   ├── migrations/
│   ├── admin.py
│   ├── apps.py
│   ├── forms.py
│   ├── models.py
│   ├── templates/
│   │   └── staff/
│   │       ├── base.html
│   │       ├── home.html
│   │       ├── staff_list.html
│   │       └── staff_detail.html
│   ├── tests.py
│   └── views.py
├── workplaces/
│   ├── migrations/
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   └── views.py
└── manage.py

3. # Создание приложений
python manage.py startapp staff
python manage.py startapp workplaces

4. # Установка зависимостей
bash
pip install django django-ckeditor==6.3.0
pip install black isort
# Установите зависимости:
bash
pip install -r requirements.txt

# Актевировать расширения
pip freeze > requirements.txt

5. # Настройка/ models.py

# staff/models.py

from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.utils import timezone
import os

class CustomUser(AbstractUser):
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other')
    ]
    
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    first_name = models.CharField(max_length=30)
    last_name = models.CharField(max_length=30)
    middle_name = models.CharField(max_length=30, blank=True)
    date_of_hire = models.DateField(blank=True, null=True)
    workstation = models.ForeignKey('workplaces.WorkStation', on_delete=models.SET_NULL, null=True)

    def clean(self):
        super().clean()
        if self.workstation:
            adjacent_stations = WorkStation.objects.filter(
                group_number=self.workstation.group_number,
                post_number__in=[self.workstation.post_number-1, self.workstation.post_number+1]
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

#  (workplaces/models.py)

from django.db import models
from staff.models import CustomUser

class WorkStation(models.Model):
    group_number = models.PositiveIntegerField()
    post_number = models.PositiveIntegerField()
    employee = models.OneToOneField('staff.CustomUser', on_delete=models.SET_NULL, null=True, blank=True)
    
    class Meta:
        unique_together = ['group_number', 'post_number']
    
    def __str__(self):
        return f"Group {self.group_number}, Post {self.post_number}"
6. # Настройка Admin

# (staff/admin.py)

from django.contrib import admin
from .models import CustomUser, Skill, EmployeeSkill, Image

class EmployeeSkillInline(admin.TabularInline):
    model = EmployeeSkill
    extra = 1

class ImageInline(admin.TabularInline):
    model = Image
    extra = 1
    ordering = ['order']

@admin.register(CustomUser)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'first_name', 'last_name', 'gender', 'date_of_hire', 'workstation')
    search_fields = ('username', 'first_name', 'last_name')
    inlines = [EmployeeSkillInline, ImageInline]
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'middle_name', 'gender', 'date_of_hire')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
        ('Work Info', {'fields': ('workstation',)}),
    )

admin.site.register(Skill)

7. # Настройка settings.py

# ... existing settings ...

AUTH_USER_MODEL = 'staff.CustomUser'

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'crispy_forms',
    'tinymce',
    'staff',
    'workplaces',
]

CRISPY_TEMPLATE_PACK = 'bootstrap4'

TINYMCE_DEFAULT_CONFIG = {
    'height': 360,
    'width': 1120,
    'menubar': True,
    'plugins': 'advlist autolink lists link image charmap print preview anchor searchreplace visualblocks code fullscreen insertdatetime media table paste code help wordcount',
    'toolbar': 'undo redo | formatselect | bold italic backcolor | alignleft aligncenter alignright alignjustify | bullist numlist outdent indent | removeformat | help',
}

STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

8. # Настройка (Views and Templates)

#  (staff/views.py)

from django.views.generic import ListView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import CustomUser

class HomeView(ListView):
    model = CustomUser
    template_name = 'staff/home.html'
    context_object_name = 'employees'
    
    def get_queryset(self):
        return CustomUser.objects.filter(date_of_hire__isnull=False).order_by('-date_of_hire')[:4]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['total_employees'] = CustomUser.objects.count()
        return context

class StaffListView(ListView):
    model = CustomUser
    template_name = 'staff/staff_list.html'
    context_object_name = 'employees'
    paginate_by = 10
    
    def get_queryset(self):
        return CustomUser.objects.filter(date_of_hire__isnull=False).order_by('-date_of_hire')

class StaffDetailView(LoginRequiredMixin, DetailView):
    model = CustomUser
    template_name = 'staff/staff_detail.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        obj = self.object
        context['experience_days'] = (timezone.now().date() - obj.date_of_hire).days if obj.date_of_hire else 0
        context['gallery'] = obj.images.exclude(pk=obj.images.first().id) if obj.images.exists() else []
        return context

9. # В папке (template) home.html

{% extends "staff/base.html" %}
{% block content %}
<h1>Latest Employees</h1>
<p>Total employees: {{ total_employees }}</p>

<div class="row">
{% for employee in employees %}
    <div class="col-md-3 mb-3">
        <div class="card">
            {% if employee.images.all %}
                <img src="{{ employee.images.first.image.url }}" class="card-img-top" alt="...">
            {% endif %}
            <div class="card-body">
                <h5 class="card-title">{{ employee.first_name }} {{ employee.last_name }}</h5>
                <ul>
                    {% for skill in employee.skills.all %}
                        <li>{{ skill.name }}: {{ employee.employeeskill_set.get(skill=skill).level }}</li>
                    {% endfor %}
                </ul>
            </div>
        </div>
    </div>
{% endfor %}
</div>
{% endblock %}

10. #   Миграции и создание базы данных

bash
python manage.py makemigrations staff workplaces
python manage.py migrate
python manage.py createsuperuser  # Создайте суперпользователя для доступа к админке
python manage.py runserver

логин Ra
пароль 1234
# 
=============================================================================================
# Работа над ошибками!
=============================================================================================
11. # **Убедитесь, что активировано виртуальное окружение:

bash
source venv/bin/activate  # Linux/MacOS
.\venv\Scripts\activate    # Windows
Установите зависимости из requirements.txt:

bash
pip install -r requirements.txt
Если файл requirements.txt ещё не создан, создайте его с помощью:

bash
pip freeze > requirements.txt 

# установите пакет:

bash
pip install django-crispy-forms
**
Обновите pip:

bash
python -m pip install --upgrade pip
Очистите кэш pip (если есть подозрения на повреждённые пакеты):

bash
pip cache purge

# Соберите статические файлы (если вы в продакшене или готовитесь к нему):

bash
python manage.py collectstatic