
from django.db import models
from django.core.validators import RegexValidator
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from decimal import Decimal


class Client(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="client",
        null=True,
        blank=True
    )

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.first_name} {self.last_name}"

class BankAccount(models.Model):
    CURRENCY_CHOICES = [
        ('UAH', 'Гривня'),
        ('USD', 'Долар'),
        ('EUR', 'Євро'),
    ]

    client = models.ForeignKey(
        Client,
        on_delete=models.CASCADE,
        related_name='accounts'
    )
    account_number = models.CharField(
        max_length=29,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^UA\d{27}$',
                message='IBAN має починатися з UA і містити 29 символів.'
            )
        ]
    )

    balance = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0.00'))],
        verbose_name='Баланс'
    )

    currency = models.CharField(
        max_length=3,
        choices=CURRENCY_CHOICES,
        default='UAH'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.account_number} - {self.client}"


class BankCard(models.Model):
    account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name='cards'
    )
    card_number = models.CharField(
        max_length=16,
        unique=True,
        validators=[
            RegexValidator(
                regex=r'^\d{16}$',
                message='Номер картки має містити рівно 16 цифр.'
            )
        ]
    )
    expiry_date = models.DateField()
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"Картка ****{self.card_number[-4:]}"


class Transaction(models.Model):
    TRANSACTION_TYPES = [
        ('deposit', 'Поповнення'),
        ('withdraw', 'Зняття коштів'),
        ('transfer', 'Переказ'),
    ]

    account = models.ForeignKey(
        BankAccount,
        on_delete=models.CASCADE,
        related_name='transactions'
    )
    target_account = models.ForeignKey(
        BankAccount,
        on_delete=models.SET_NULL,
        related_name='incoming_transactions',
        null=True,
        blank=True,
        verbose_name='Рахунок отримувача'
    )
    transaction_type = models.CharField(
        max_length=10,
        choices=TRANSACTION_TYPES
    )
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    created_at = models.DateTimeField(auto_now_add=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return f"{self.get_transaction_type_display()} - {self.amount}"

class Profile(models.Model):
    avatar = models.ImageField(upload_to='avatar_media/', blank=True,  null=True)
    bio = models.TextField(blank=True, null=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)



