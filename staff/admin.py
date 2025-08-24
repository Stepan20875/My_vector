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
