
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import TemplateView, ListView, CreateView
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import ClientForm, BankAccountForm, BankCardForm, TransactionForm
from .models import Client, BankAccount, BankCard, Transaction
from django import forms
from django.db import transaction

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

# Створення профілю клієнта
class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = 'Bank/form.html'
    success_url = reverse_lazy('Bank:profile')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Створити профіль клієнта'
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)


# Створення банківського рахунку
class AccountCreateView(LoginRequiredMixin, CreateView):
    model = BankAccount
    form_class = BankAccountForm
    template_name = 'Bank/form.html'
    success_url = reverse_lazy('Bank:accounts')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Створити банківський рахунок'
        return context

    def form_valid(self, form):
        client = getattr(self.request.user, 'client', None)

        if client is None:
            form.add_error(None, 'Спочатку створіть профіль клієнта.')
            return self.form_invalid(form)

        form.instance.client = client
        return super().form_valid(form)

class CardCreateView(LoginRequiredMixin, CreateView):
    model = BankCard
    form_class = BankCardForm
    template_name = 'Bank/form.html'
    success_url = reverse_lazy('Bank:cards')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Створити банківську картку'
        return context

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields['account'].queryset = BankAccount.objects.filter(
            client__user=self.request.user
        )
        return form

class TransactionCreateView(LoginRequiredMixin, CreateView):
    model = Transaction
    form_class = TransactionForm
    template_name = 'Bank/form.html'
    success_url = reverse_lazy('Bank:transactions')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['title'] = 'Створити транзакцію'
        return context

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        account = form.cleaned_data['account']
        target = form.cleaned_data['target_account']
        amount = form.cleaned_data['amount']
        transaction_type = form.cleaned_data['transaction_type']

        if transaction_type == 'transfer':
            if not target:
                form.add_error('target_account', 'Оберіть рахунок отримувача.')
                return self.form_invalid(form)

            if account == target:
                form.add_error('target_account', 'Не можна переказати кошти на той самий рахунок.')
                return self.form_invalid(form)

            if account.currency != target.currency:
                form.add_error('target_account', 'Валюти рахунків мають збігатися.')
                return self.form_invalid(form)

        elif transaction_type == 'withdraw' and account.balance < amount:
            form.add_error('amount', 'Недостатньо коштів на рахунку.')
            return self.form_invalid(form)

        if amount <= 0:
            form.add_error('amount', 'Сума має бути більшою за нуль.')
            return self.form_invalid(form)

        with transaction.atomic():
            account = BankAccount.objects.select_for_update().get(pk=account.pk)

            if transaction_type == 'deposit':
                account.balance += amount

            elif transaction_type == 'withdraw':
                if account.balance < amount:
                    form.add_error('amount', 'Недостатньо коштів на рахунку.')
                    return self.form_invalid(form)
                account.balance -= amount

            elif transaction_type == 'transfer':
                target = BankAccount.objects.select_for_update().get(pk=target.pk)

                if account.balance < amount:
                    form.add_error('amount', 'Недостатньо коштів для переказу.')
                    return self.form_invalid(form)

                target.balance += amount
                target.save()

                account.balance -= amount

            account.save()

            transaction_obj = form.save(commit=False)
            transaction_obj.account = account

            if transaction_type != 'transfer':
                transaction_obj.target_account = None

            transaction_obj.save()

        return super().form_valid(form)