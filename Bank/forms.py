from django import forms

from .models import BankAccount, BankCard, Client, Transaction


# Форма створення клієнта
class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['first_name', 'last_name', 'email', 'phone']


# Форма створення банківського рахунку
class BankAccountForm(forms.ModelForm):
    class Meta:
        model = BankAccount
        fields = ['account_number', 'currency']


# Форма створення банківської картки
class BankCardForm(forms.ModelForm):
    class Meta:
        model = BankCard
        fields = ['account', 'card_number', 'expiry_date', 'is_active']

        widgets = {
            'expiry_date': forms.DateInput(
                attrs={'type': 'date'}
            ),
        }


# Форма створення транзакції
class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = [
            'account',
            'transaction_type',
            'amount',
            'description'
        ]