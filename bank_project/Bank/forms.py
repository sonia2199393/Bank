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
            'target_account',
            'transaction_type',
            'amount',
            'description'
        ]

    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)

        if user:
            self.fields['account'].queryset = BankAccount.objects.filter(
                client__user=user
            )
            self.fields['target_account'].queryset = BankAccount.objects.filter(
                client__user=user
            )

        self.fields['target_account'].required = False
        self.fields['target_account'].label = 'Рахунок отримувача'