# Рекомендації для Django-проєкту Bank System

Цей документ описує, що в проєкті не узгоджено, що треба виправити, які файли треба створити з нуля, і навіщо потрібна кожна зміна.

## 1. Загальний стан проєкту

У проєкті вже є основні банківські моделі:

- `Client`;
- `BankAccount`;
- `BankCard`;
- `Transaction`;
- `Profile`.

Також є сторінки:

- головна;
- список клієнтів;
- список рахунків;
- список карток;
- список транзакцій;
- login;
- register;
- profile.

Але зараз це більше схоже на довідник даних, ніж на повноцінну банківську систему.

Основні проблеми:

1. Login/logout redirect налаштований на неіснуючий namespace `tasks`.
2. Шаблони `login.html`, `register.html`, `profile.html` порожні.
3. Банківські сторінки відкриті для всіх.
4. `Client` не пов'язаний із `User`.
5. Немає форм для створення клієнта, рахунку, картки, транзакції.
6. Транзакції не змінюють баланс рахунку.
7. Немає логіки переказу між рахунками.
8. Адмінка порожня.
9. Немає нормального `requirements.txt`.
10. Тестів дуже мало.

## 2. Виправити redirects у `settings.py`

Файл:

```text
bank_project/settings.py
```

Зараз у файлі є:

```python
LOGIN_REDIRECT_URL = "tasks:task-list"
LOGOUT_REDIRECT_URL = "tasks:task-list"

LOGIN_URL = "/login/"
```

Це помилка, бо в цьому проєкті немає app `tasks` і немає URL name `task-list`.

### Треба замінити на:

```python
LOGIN_REDIRECT_URL = "Bank:home"
LOGOUT_REDIRECT_URL = "Bank:home"
LOGIN_URL = "Bank:login"
```

### Навіщо

Після успішного входу Django має знати, куди перекинути користувача.

Зараз він намагається знайти:

```text
tasks:task-list
```

А такого маршруту немає. Через це після логіну або logout може бути помилка `NoReverseMatch`.

`Bank:home` існує, бо у `Bank/urls.py` є:

```python
path('', HomeView.as_view(), name='home')
```

## 3. Виправити локалізацію і static URL

У `settings.py` зараз:

```python
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
STATIC_URL = 'static/'
```

Рекомендовано:

```python
LANGUAGE_CODE = 'uk'
TIME_ZONE = 'Europe/Kyiv'
STATIC_URL = '/static/'
```

### Навіщо

`LANGUAGE_CODE = 'uk'`

Проєкт українською, тому логічно встановити українську локаль.

`TIME_ZONE = 'Europe/Kyiv'`

Банківські транзакції мають показувати локальний час, а не UTC.

`STATIC_URL = '/static/'`

Так стандартніше для Django. URL static-файлів краще починати зі `/`.

## 4. Очистити `bank_project/urls.py`

Файл:

```text
bank_project/urls.py
```

Зараз там є дублікати імпортів:

```python
from django.urls import path,include
from django.conf.urls.static import static
from django.conf import settings
from django.urls import path
from django.contrib import admin
from django.urls import path, include
```

### Рекомендований варіант:

```python
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('Bank.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
```

### Навіщо

1. Прибираємо дублювання.
2. Підключаємо media-файли тільки в режимі розробки.
3. Код стає чистішим і зрозумілішим.

## 5. Заповнити `login.html`

Файл:

```text
Bank/templates/Bank/login.html
```

Зараз це порожній HTML-шаблон.

### Треба замінити весь вміст на:

```html
{% extends 'Bank/base.html' %}

{% block title %}Вхід | Bank System{% endblock %}

{% block content %}
<div class="form-box">
    <h2>Вхід</h2>

    <form method="post">
        {% csrf_token %}
        {{ form.as_p }}

        {% if next %}
            <input type="hidden" name="next" value="{{ next }}">
        {% endif %}

        <button class="btn" type="submit">Увійти</button>
    </form>

    <p style="margin-top: 15px;">
        Немає акаунта?
        <a href="{% url 'Bank:register' %}">Зареєструватися</a>
    </p>
</div>
{% endblock %}
```

### Навіщо

`CustomLoginView` у `views.py` використовує:

```python
template_name = 'Bank/login.html'
```

Але якщо шаблон пустий, користувач не бачить форму входу.

Приховане поле `next` потрібне, щоб після входу повернути користувача на сторінку, яку він хотів відкрити.

## 6. Заповнити `register.html`

Файл:

```text
Bank/templates/Bank/register.html
```

Зараз він також порожній.

### Треба замінити весь вміст на:

```html
{% extends 'Bank/base.html' %}

{% block title %}Реєстрація | Bank System{% endblock %}

{% block content %}
<div class="form-box">
    <h2>Реєстрація</h2>

    <form method="post">
        {% csrf_token %}
        {{ form.as_p }}
        <button class="btn" type="submit">Зареєструватися</button>
    </form>

    <p style="margin-top: 15px;">
        Вже маєте акаунт?
        <a href="{% url 'Bank:login' %}">Увійти</a>
    </p>
</div>
{% endblock %}
```

### Навіщо

`RegisterView` уже є:

```python
class RegisterView(CreateView):
    form_class = UserCreationForm
    template_name = 'Bank/register.html'
```

Але без нормального шаблону реєстрація не працює для користувача.

## 7. Заповнити `profile.html`

Файл:

```text
Bank/templates/Bank/profile.html
```

Зараз він порожній.

Після того як `Client` буде пов'язаний із `User`, профіль має показувати:

- username;
- дані клієнта;
- рахунки;
- картки;
- останні транзакції.

### Шаблон:

```html
{% extends 'Bank/base.html' %}

{% block title %}Профіль | Bank System{% endblock %}

{% block content %}
<h2>Профіль користувача</h2>

<div class="form-box">
    <h3>{{ user.username }}</h3>

    {% if client %}
        <p><strong>Ім'я:</strong> {{ client.first_name }} {{ client.last_name }}</p>
        <p><strong>Email:</strong> {{ client.email }}</p>
        <p><strong>Телефон:</strong> {{ client.phone }}</p>
    {% else %}
        <p>Профіль клієнта ще не створено.</p>
        <a class="btn" href="{% url 'Bank:client_create' %}">Створити профіль клієнта</a>
    {% endif %}
</div>

<h3>Мої рахунки</h3>

{% for account in accounts %}
    <div class="form-box">
        <p><strong>Рахунок:</strong> {{ account.account_number }}</p>
        <p><strong>Баланс:</strong> {{ account.balance }} {{ account.currency }}</p>
    </div>
{% empty %}
    <p>У вас ще немає рахунків.</p>
{% endfor %}

{% endblock %}
```

### Навіщо

Сторінка профілю має бути центром особистих банківських даних користувача.

## 8. Пов'язати `Client` із `User`

Файл:

```text
Bank/models.py
```

Зараз:

```python
class Client(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    phone = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
```

### Рекомендовано змінити на:

```python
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
```

### Навіщо

Зараз `Client` існує окремо від Django-користувача.

Через це неможливо нормально сказати:

```text
цей користувач бачить тільки свої рахунки
```

Зв'язок `OneToOneField` означає:

```text
один User = один Client
```

`null=True, blank=True` краще залишити на першому етапі, щоб міграція не зламалася через уже існуючих клієнтів у базі.

Після зміни моделі:

```powershell
python manage.py makemigrations
python manage.py migrate
```

## 9. Додати `__str__` до Profile

У `models.py` зараз:

```python
class Profile(models.Model):
    avatar = models.ImageField(upload_to='avatar_media/', blank=True,  null=True)
    bio = models.TextField(blank=True, null=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE)
```

Додати:

```python
def __str__(self):
    return f"Профіль {self.user.username}"
```

### Навіщо

В адмінці замість `Profile object (1)` буде зрозумілий текст:

```text
Профіль username
```

## 10. Створити `forms.py`

Файл треба створити з нуля:

```text
Bank/forms.py
```

### Код:

```python
from django import forms

from .models import BankAccount, BankCard, Client, Transaction


class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ["first_name", "last_name", "email", "phone"]


class BankAccountForm(forms.ModelForm):
    class Meta:
        model = BankAccount
        fields = ["account_number", "currency"]


class BankCardForm(forms.ModelForm):
    class Meta:
        model = BankCard
        fields = ["account", "card_number", "expiry_date", "is_active"]
        widgets = {
            "expiry_date": forms.DateInput(attrs={"type": "date"}),
        }


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ["account", "transaction_type", "amount", "description"]
```

### Навіщо

Зараз у проєкті є тільки перегляд списків. Дані не можна зручно створювати через сайт.

Форми потрібні для:

- створення клієнта;
- створення рахунку;
- створення картки;
- створення транзакції.

## 11. Додати `LoginRequiredMixin`

Файл:

```text
Bank/views.py
```

Додати імпорт:

```python
from django.contrib.auth.mixins import LoginRequiredMixin
```

Зараз списки відкриті для всіх:

```python
class AccountListView(ListView):
    model = BankAccount
```

### Треба:

```python
class AccountListView(LoginRequiredMixin, ListView):
    model = BankAccount
    template_name = 'Bank/accounts.html'
    context_object_name = 'accounts'

    def get_queryset(self):
        return BankAccount.objects.filter(client__user=self.request.user)
```

Аналогічно:

```python
class CardListView(LoginRequiredMixin, ListView):
    ...

class TransactionListView(LoginRequiredMixin, ListView):
    ...

class ProfileView(LoginRequiredMixin, TemplateView):
    ...
```

### Навіщо

Банківські дані не мають бути публічними.

Користувач повинен бачити тільки свої:

- рахунки;
- картки;
- транзакції.

## 12. Оновити ProfileView

Зараз:

```python
class ProfileView(TemplateView):
    template_name = 'Bank/profile.html'
```

### Рекомендовано:

```python
class ProfileView(LoginRequiredMixin, TemplateView):
    template_name = 'Bank/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        client = getattr(self.request.user, "client", None)

        context["client"] = client

        if client:
            context["accounts"] = BankAccount.objects.filter(client=client)
        else:
            context["accounts"] = []

        return context
```

### Навіщо

Профіль має показувати дані саме поточного користувача, а не бути пустою сторінкою.

## 13. Створити універсальний шаблон форми

Файл треба створити:

```text
Bank/templates/Bank/form.html
```

### Код:

```html
{% extends 'Bank/base.html' %}

{% block title %}{{ title|default:"Форма" }} | Bank System{% endblock %}

{% block content %}
<div class="form-box">
    <h2>{{ title|default:"Форма" }}</h2>

    <form method="post" enctype="multipart/form-data">
        {% csrf_token %}
        {{ form.as_p }}
        <button class="btn" type="submit">Зберегти</button>
    </form>
</div>
{% endblock %}
```

### Навіщо

Один шаблон можна використати для:

- створення клієнта;
- створення рахунку;
- створення картки;
- створення транзакції;
- редагування профілю в майбутньому.

## 14. Додати ClientCreateView

У `views.py` імпортувати форми:

```python
from .forms import BankAccountForm, BankCardForm, ClientForm, TransactionForm
```

Додати view:

```python
class ClientCreateView(LoginRequiredMixin, CreateView):
    model = Client
    form_class = ClientForm
    template_name = "Bank/form.html"
    success_url = reverse_lazy("Bank:profile")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Створити профіль клієнта"
        return context

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
```

У `Bank/urls.py` додати:

```python
path('clients/create/', ClientCreateView.as_view(), name='client_create'),
```

### Навіщо

Після реєстрації користувач має створити банківський профіль клієнта.

## 15. Додати AccountCreateView

### View:

```python
class AccountCreateView(LoginRequiredMixin, CreateView):
    model = BankAccount
    form_class = BankAccountForm
    template_name = "Bank/form.html"
    success_url = reverse_lazy("Bank:accounts")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Створити банківський рахунок"
        return context

    def form_valid(self, form):
        client = getattr(self.request.user, "client", None)

        if client is None:
            form.add_error(None, "Спочатку створіть профіль клієнта.")
            return self.form_invalid(form)

        form.instance.client = client
        return super().form_valid(form)
```

### URL:

```python
path('accounts/create/', AccountCreateView.as_view(), name='account_create'),
```

### Навіщо

Рахунок має належати клієнту поточного користувача. Користувач не повинен обирати чужого клієнта вручну.

## 16. Додати CardCreateView

### View:

```python
class CardCreateView(LoginRequiredMixin, CreateView):
    model = BankCard
    form_class = BankCardForm
    template_name = "Bank/form.html"
    success_url = reverse_lazy("Bank:cards")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Створити банківську картку"
        return context

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        client = getattr(self.request.user, "client", None)

        if client:
            form.fields["account"].queryset = BankAccount.objects.filter(client=client)
        else:
            form.fields["account"].queryset = BankAccount.objects.none()

        return form
```

### URL:

```python
path('cards/create/', CardCreateView.as_view(), name='card_create'),
```

### Навіщо

Користувач має створювати картку тільки для своїх рахунків.

## 17. Додати TransactionCreateView

Цю view варто дати учню як окреме завдання, бо тут найважливіша банківська логіка.

### Що вона має робити

1. Отримати форму транзакції.
2. Перевірити, що рахунок належить поточному користувачу.
3. Якщо тип `deposit`, додати суму до балансу.
4. Якщо тип `withdraw`, перевірити баланс і відняти суму.
5. Якщо тип `transfer`, потрібен рахунок-отримувач.
6. Зберегти транзакцію.
7. Оновити баланс рахунку.

### Мінімальний варіант без transfer

```python
from django.db import transaction as db_transaction


class TransactionCreateView(LoginRequiredMixin, CreateView):
    model = Transaction
    form_class = TransactionForm
    template_name = "Bank/form.html"
    success_url = reverse_lazy("Bank:transactions")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["title"] = "Створити транзакцію"
        return context

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        client = getattr(self.request.user, "client", None)

        if client:
            form.fields["account"].queryset = BankAccount.objects.filter(client=client)
        else:
            form.fields["account"].queryset = BankAccount.objects.none()

        return form

    @db_transaction.atomic
    def form_valid(self, form):
        bank_transaction = form.save(commit=False)
        account = bank_transaction.account
        amount = bank_transaction.amount

        if bank_transaction.transaction_type == "deposit":
            account.balance += amount

        elif bank_transaction.transaction_type == "withdraw":
            if account.balance < amount:
                form.add_error("amount", "Недостатньо коштів на рахунку.")
                return self.form_invalid(form)

            account.balance -= amount

        elif bank_transaction.transaction_type == "transfer":
            form.add_error("transaction_type", "Перекази треба реалізувати окремо.")
            return self.form_invalid(form)

        account.save(update_fields=["balance"])
        bank_transaction.save()

        return super().form_valid(form)
```

### URL:

```python
path('transactions/create/', TransactionCreateView.as_view(), name='transaction_create'),
```

### Навіщо

Зараз `Transaction` - це просто запис у таблиці. Але в банківській системі транзакція має змінювати баланс.

`@db_transaction.atomic` потрібен, щоб зміна балансу і створення транзакції були однією операцією. Якщо щось піде не так, база не залишиться в напівоновленому стані.

## 18. Якщо потрібні перекази між рахунками

Зараз модель `Transaction` має тільки:

```python
account = models.ForeignKey(BankAccount, ...)
```

Для переказу потрібен рахунок-отримувач.

### Додати в модель:

```python
target_account = models.ForeignKey(
    BankAccount,
    on_delete=models.CASCADE,
    related_name="incoming_transactions",
    null=True,
    blank=True
)
```

Після цього:

```powershell
python manage.py makemigrations
python manage.py migrate
```

### Логіка transfer

Для `transfer`:

1. Перевірити, що `target_account` вказаний.
2. Перевірити, що `account` і `target_account` не однакові.
3. Перевірити, що баланс достатній.
4. Відняти суму з `account`.
5. Додати суму до `target_account`.
6. Зберегти обидва рахунки.
7. Зберегти транзакцію.

Це велика частина логіки, її варто реалізувати учню самостійно.

## 19. Оновити спискові views, щоб показувати тільки дані користувача

### AccountListView

```python
class AccountListView(LoginRequiredMixin, ListView):
    model = BankAccount
    template_name = 'Bank/accounts.html'
    context_object_name = 'accounts'

    def get_queryset(self):
        return BankAccount.objects.filter(client__user=self.request.user)
```

### CardListView

```python
class CardListView(LoginRequiredMixin, ListView):
    model = BankCard
    template_name = 'Bank/cards.html'
    context_object_name = 'cards'

    def get_queryset(self):
        return BankCard.objects.filter(account__client__user=self.request.user)
```

### TransactionListView

```python
class TransactionListView(LoginRequiredMixin, ListView):
    model = Transaction
    template_name = 'Bank/transactions.html'
    context_object_name = 'transactions'

    def get_queryset(self):
        return Transaction.objects.filter(
            account__client__user=self.request.user
        ).select_related("account", "account__client")
```

### Навіщо

Без цього всі користувачі бачать усі банківські дані.

## 20. Оновити URL-и

Файл:

```text
Bank/urls.py
```

Після додавання нових views треба імпортувати:

```python
ClientCreateView,
AccountCreateView,
CardCreateView,
TransactionCreateView,
```

І додати маршрути:

```python
path('clients/create/', ClientCreateView.as_view(), name='client_create'),
path('accounts/create/', AccountCreateView.as_view(), name='account_create'),
path('cards/create/', CardCreateView.as_view(), name='card_create'),
path('transactions/create/', TransactionCreateView.as_view(), name='transaction_create'),
```

### Навіщо

Без URL користувач не зможе потрапити на нові сторінки створення.

## 21. Додати кнопки створення в шаблони

### `clients.html`

Після заголовка:

```html
<a class="btn" href="{% url 'Bank:client_create' %}">Створити клієнта</a>
```

### `accounts.html`

```html
<a class="btn" href="{% url 'Bank:account_create' %}">Створити рахунок</a>
```

### `cards.html`

```html
<a class="btn" href="{% url 'Bank:card_create' %}">Створити картку</a>
```

### `transactions.html`

```html
<a class="btn" href="{% url 'Bank:transaction_create' %}">Створити транзакцію</a>
```

### Навіщо

Навіть якщо URL і view існують, користувач має бачити кнопку, куди натиснути.

## 22. Зареєструвати моделі в адмінці

Файл:

```text
Bank/admin.py
```

Зараз:

```python
from django.contrib import admin

# Register your models here.
```

### Мінімальний варіант:

```python
from django.contrib import admin

from .models import BankAccount, BankCard, Client, Profile, Transaction

admin.site.register(Client)
admin.site.register(BankAccount)
admin.site.register(BankCard)
admin.site.register(Transaction)
admin.site.register(Profile)
```

### Кращий варіант:

```python
from django.contrib import admin

from .models import BankAccount, BankCard, Client, Profile, Transaction


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = ("id", "first_name", "last_name", "email", "phone", "created_at")
    search_fields = ("first_name", "last_name", "email", "phone")
    list_filter = ("created_at",)


@admin.register(BankAccount)
class BankAccountAdmin(admin.ModelAdmin):
    list_display = ("id", "account_number", "client", "balance", "currency", "created_at")
    search_fields = ("account_number", "client__first_name", "client__last_name")
    list_filter = ("currency", "created_at")


@admin.register(BankCard)
class BankCardAdmin(admin.ModelAdmin):
    list_display = ("id", "masked_card", "account", "expiry_date", "is_active")
    list_filter = ("is_active", "expiry_date")
    search_fields = ("card_number", "account__account_number")

    def masked_card(self, obj):
        return str(obj)

    masked_card.short_description = "Картка"


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ("id", "account", "transaction_type", "amount", "created_at")
    list_filter = ("transaction_type", "created_at")
    search_fields = ("account__account_number", "description")


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ("id", "user", "avatar")
    search_fields = ("user__username", "bio")
```

### Навіщо

Адмінка має бути робочим інструментом для перевірки даних.

## 23. Покращити модель BankCard

Зараз:

```python
card_number = models.CharField(max_length=16, unique=True)
```

Для навчального проєкту нормально, але варто додати валідатор або хоча б пояснити, що картка має мати 16 цифр.

### Простий варіант:

```python
from django.core.validators import RegexValidator

card_number = models.CharField(
    max_length=16,
    unique=True,
    validators=[
        RegexValidator(
            regex=r"^\d{16}$",
            message="Номер картки має містити рівно 16 цифр."
        )
    ]
)
```

### Навіщо

Без валідації можна зберегти:

```text
abc
123
hello-card
```

Це погано для банківської моделі.

## 24. Покращити модель BankAccount

Зараз:

```python
account_number = models.CharField(max_length=29, unique=True)
```

Для України можна пояснити IBAN-формат, але для навчального проєкту достатньо перевірити довжину.

Варіант:

```python
from django.core.validators import RegexValidator

account_number = models.CharField(
    max_length=29,
    unique=True,
    validators=[
        RegexValidator(
            regex=r"^UA\d{27}$",
            message="IBAN має починатися з UA і містити 29 символів."
        )
    ]
)
```

### Навіщо

Так рахунок буде схожий на реальний банківський IBAN.

## 25. Не давати користувачу вручну задавати баланс при створенні рахунку

У моделі:

```python
balance = models.DecimalField(..., default=0)
```

У `BankAccountForm` баланс не включено в fields:

```python
fields = ["account_number", "currency"]
```

Це правильно.

### Чому

Баланс має змінюватися тільки через транзакції:

- поповнення;
- зняття;
- переказ.

Користувач не має просто написати собі баланс вручну.

## 26. Оновити `base.html` для messages

У `base.html` варто додати блок повідомлень після `<main>` або на початку `<main>`:

```html
<main>
    {% if messages %}
        {% for message in messages %}
            <div class="form-box">
                {{ message }}
            </div>
        {% endfor %}
    {% endif %}

    {% block content %}
    {% endblock %}
</main>
```

### Навіщо

Views зможуть показувати:

- "Рахунок створено";
- "Недостатньо коштів";
- "Спочатку створіть профіль клієнта";
- "Транзакцію виконано".

## 27. Додати повідомлення в views

Імпорт:

```python
from django.contrib import messages
```

Приклад:

```python
messages.success(self.request, "Рахунок створено.")
```

або:

```python
messages.error(self.request, "Недостатньо коштів на рахунку.")
```

### Навіщо

Користувач має розуміти, що сталося після натискання кнопки.

## 28. Тести, які треба додати

Файл:

```text
Bank/tests.py
```

Зараз є тільки тест `Client.__str__`.

Варто додати:

1. Неавторизований користувач не може бачити рахунки.
2. Авторизований користувач бачить тільки свої рахунки.
3. Користувач може створити клієнтський профіль.
4. Користувач може створити рахунок.
5. Поповнення збільшує баланс.
6. Зняття зменшує баланс.
7. Зняття більше балансу не дозволене.

Приклад тесту:

```python
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import BankAccount, Client


class BankAccessTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="user1",
            password="testpass123"
        )
        self.client_profile = Client.objects.create(
            user=self.user,
            first_name="Іван",
            last_name="Петренко",
            email="ivan@example.com",
            phone="0991234567",
        )

    def test_accounts_require_login(self):
        response = self.client.get(reverse("Bank:accounts"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("Bank:login"), response.url)

    def test_user_sees_own_account(self):
        BankAccount.objects.create(
            client=self.client_profile,
            account_number="UA123456789012345678901234567",
            balance=Decimal("100.00"),
            currency="UAH",
        )

        self.client.login(username="user1", password="testpass123")
        response = self.client.get(reverse("Bank:accounts"))

        self.assertContains(response, "UA123456789012345678901234567")
```

## 29. Додати `requirements.txt`

У корені проєкту треба створити:

```text
requirements.txt
```

Команда:

```powershell
python -m pip freeze > requirements.txt
```

Мінімально:

```text
Django>=6.1,<6.2
Pillow>=11,<13
```

### Навіщо

Без `requirements.txt` проєкт складно запустити на іншому комп'ютері.

## 30. Додати README

Файл:

```text
README.md
```

Приклад:

```md
# Bank System

Навчальний Django-проєкт банківської системи.

## Можливості

- реєстрація користувача;
- створення профілю клієнта;
- створення банківського рахунку;
- створення картки;
- перегляд транзакцій;
- поповнення і зняття коштів.

## Запуск

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Адреси

- Сайт: http://127.0.0.1:8000/
- Адмінка: http://127.0.0.1:8000/admin/
```

## 31. Перевірка, яку я зробив

Команда:

```powershell
python -m py_compile bank_project\settings.py bank_project\urls.py Bank\models.py Bank\views.py Bank\urls.py Bank\admin.py Bank\tests.py
```

пройшла без синтаксичних помилок.

Команда:

```powershell
python manage.py check
```

не запустилася, бо в поточному середовищі немає Django:

```text
ModuleNotFoundError: No module named 'django'
```

Щоб перевірити проєкт повністю:

```powershell
python -m venv .venv
.\.venv\Scripts\activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py runserver
```

## 32. Рекомендований порядок виправлень

1. Виправити `LOGIN_REDIRECT_URL`, `LOGOUT_REDIRECT_URL`, `LOGIN_URL`.
2. Заповнити `login.html`, `register.html`, `profile.html`.
3. Пов'язати `Client` із `User`.
4. Додати `LoginRequiredMixin` до банківських сторінок.
5. Створити `forms.py`.
6. Створити `form.html`.
7. Додати `ClientCreateView`.
8. Додати `AccountCreateView`.
9. Додати `CardCreateView`.
10. Реалізувати `TransactionCreateView`.
11. Додати URL-и для create-сторінок.
12. Додати кнопки створення в шаблони.
13. Зареєструвати моделі в адмінці.
14. Додати тести.
15. Додати `requirements.txt` і `README.md`.

## 33. Головний висновок

Зараз у проєкті є хороша база моделей, але не вистачає прикладної логіки.

Найважливіше:

```text
User -> Client -> BankAccount -> BankCard -> Transaction
```

Цей ланцюжок має бути чітко пов'язаний.

Користувач має бачити тільки свої банківські дані, а баланс рахунку має змінюватися тільки через транзакції.
