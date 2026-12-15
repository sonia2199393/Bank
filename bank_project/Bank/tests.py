
from decimal import Decimal
from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse

from .models import Client, BankAccount, BankCard, Transaction


class BankSystemTests(TestCase):

    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            password='TestPassword123'
        )

        self.client_obj = Client.objects.create(
            user=self.user,
            first_name='Іван',
            last_name='Петренко',
            email='ivan@test.com',
            phone='+380991234567'
        )

        self.account = BankAccount.objects.create(
            client=self.client_obj,
            account_number='UA123456789012345678901234567',
            balance=Decimal('1000.00'),
            currency='UAH'
        )

    def test_client_creation(self):
        self.assertEqual(self.client_obj.first_name, 'Іван')
        self.assertEqual(str(self.client_obj), 'Іван Петренко')

    def test_account_creation(self):
        self.assertEqual(self.account.balance, Decimal('1000.00'))
        self.assertEqual(self.account.currency, 'UAH')

    def test_card_creation(self):
        card = BankCard.objects.create(
            account=self.account,
            card_number='1234567890123456',
            expiry_date='2028-12-31'
        )
        self.assertTrue(card.is_active)
        self.assertEqual(str(card), 'Картка ****3456')

    def test_transaction_creation(self):
        transaction = Transaction.objects.create(
            account=self.account,
            transaction_type='deposit',
            amount=Decimal('100.00'),
            description='Тестове поповнення'
        )
        self.assertEqual(transaction.amount, Decimal('100.00'))

    def test_transactions_require_login(self):
        response = self.client.get(reverse('Bank:transactions'))
        self.assertEqual(response.status_code, 302)
