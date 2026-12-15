
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, CreateView
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin


from .models import Client, BankAccount, BankCard, Transaction

from django import forms


class CustomUserCreationForm(UserCreationForm):
    username = forms.CharField(
        max_length=150,
        label="Нікнейм",
        help_text="Введіть будь-який зручний нікнейм."
    )

    password1 = forms.CharField(
        label="Пароль",
        widget=forms.PasswordInput
    )

    password2 = forms.CharField(
        label="Повторіть пароль",
        widget=forms.PasswordInput
    )

# Головна сторінка
class HomeView(TemplateView):
    template_name = 'Bank/home.html'


# Авторизація
class CustomLoginView(LoginView):
    template_name = 'Bank/login.html'
    redirect_authenticated_user = True


# Вихід з акаунта
class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('Bank:login')


# Реєстрація
class RegisterView(CreateView):
    form_class = CustomUserCreationForm
    template_name = 'Bank/register.html'
    success_url = reverse_lazy('Bank:home')

    def form_valid(self, form):
        response = super().form_valid(form)
        login(self.request, self.object)
        return response


# Профіль
# Профіль користувача
class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'Bank/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        client = getattr(self.request.user, 'client', None)

        context['client'] = client

        if client:
            context['accounts'] = BankAccount.objects.filter(client=client)
        else:
            context['accounts'] = []

        return context


# Список клієнтів
class ClientListView(LoginRequiredMixin, ListView):
    model = Client
    template_name = 'Bank/clients.html'
    context_object_name = 'clients'

    def get_queryset(self):
        return Client.objects.filter(user=self.request.user)


# Список рахунків
class AccountListView(LoginRequiredMixin, ListView):
    model = BankAccount
    template_name = 'Bank/accounts.html'
    context_object_name = 'accounts'

    def get_queryset(self):
        return BankAccount.objects.filter(client__user=self.request.user)


# Список карток
class CardListView(LoginRequiredMixin, ListView):
    model = BankCard
    template_name = 'Bank/cards.html'
    context_object_name = 'cards'

    def get_queryset(self):
        return BankCard.objects.filter(
            account__client__user=self.request.user
        )


# Список транзакцій
class TransactionListView(LoginRequiredMixin, ListView):
    model = Transaction
    template_name = 'Bank/transactions.html'
    context_object_name = 'transactions'

    def get_queryset(self):
        return Transaction.objects.filter(
            account__client__user=self.request.user
        ).select_related('account', 'account__client')


