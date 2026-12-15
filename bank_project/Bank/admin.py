from django.contrib import admin
from .models import Client, BankAccount, BankCard, Transaction, Profile


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ('first_name', 'last_name', 'email', 'phone')
    search_fields = ('first_name', 'last_name', 'email')


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ('account_number', 'client', 'balance', 'currency')
    search_fields = ('account_number',)


@admin.register(BankCard)
class BankCardAdmin(admin.ModelAdmin):
    list_display = ('card_number', 'account', 'expiry_date', 'is_active')


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('account', 'transaction_type', 'amount', 'created_at')
    list_filter = ('transaction_type', 'created_at')


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user',)
# Register your models here.
