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
