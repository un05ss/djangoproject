from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView as DjangoLoginView, LogoutView as DjangoLogoutView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.db.models import Count
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView, UpdateView

from notes.models import Comment, Note, Notification
from .forms import LoginForm, ProfileForm, RegisterForm


class RegisterView(FormView):
    template_name = 'users/register.html'
    form_class = RegisterForm
    success_url = reverse_lazy('users:dashboard')

    def form_valid(self, form):
        user = form.save()
        login(self.request, user)
        messages.success(self.request, 'Bienvenue sur l’application de notes collaboratives !')
        return super().form_valid(form)


class LoginView(DjangoLoginView):
    template_name = 'users/login.html'
    authentication_form = LoginForm


class LogoutView(DjangoLogoutView):
    next_page = reverse_lazy('home')


class ProfileView(LoginRequiredMixin, UpdateView):
    model = User
    form_class = ProfileForm
    template_name = 'users/profile.html'
    success_url = reverse_lazy('users:profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, 'Profil mis à jour avec succès.')
        return super().form_valid(form)


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'users/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['created_notes'] = Note.objects.filter(owner=self.request.user).count()
        context['shared_notes'] = Note.objects.filter(shared_with=self.request.user).distinct().count()
        context['comments_received'] = Comment.objects.filter(note__owner=self.request.user).count()
        context['notifications'] = Notification.objects.filter(recipient=self.request.user)[:10]
        return context
