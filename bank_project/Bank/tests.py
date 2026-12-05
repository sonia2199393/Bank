from django.test import TestCase
from .models import Client

class ClientModelTest(TestCase):

    def setUp(self):
        Client.objects.create(first_name="Іван", last_name="Петренко",
                              email="ivan@gmail.com", phone="0991234567")

    def test_string_representation(self):
        client = Client.objects.get(id=1)
        self.assertEqual(str(client), "Іван Петренко")