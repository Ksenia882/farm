from decimal import Decimal
import math

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.conf import settings
from django.db import models


class Farm(models.Model):
    owner = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="owned_farm")
    name = models.CharField("Название хозяйства", max_length=150, default="Моё хозяйство")

    def __str__(self):
        return self.name


class Membership(models.Model):
    class Role(models.TextChoices):
        MANAGER = "manager", "Управляющий"
        VIEWER = "viewer", "Наблюдатель"

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="members")
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="membership")
    role = models.CharField("Роль", max_length=12, choices=Role.choices)

    def __str__(self):
        return f"{self.user} · {self.get_role_display()}"


class Asset(models.Model):
    class Category(models.TextChoices):
        ANIMALS = "animals", "Животноводство"
        CROPS = "crops", "Растениеводство"
        EQUIPMENT = "equipment", "Техника"
        STOCK = "stock", "Склад"

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="assets")
    category = models.CharField("Раздел", max_length=20, choices=Category.choices)
    name = models.CharField("Название", max_length=150)
    location = models.CharField("Место / категория", max_length=150, blank=True)
    quantity = models.DecimalField("Количество", max_digits=12, decimal_places=2, default=0,
                                  validators=[MinValueValidator(0)])
    unit = models.CharField("Единица измерения", max_length=30, blank=True)
    date = models.DateField("Дата", null=True, blank=True)
    notes = models.TextField("Примечание", blank=True)

    class Meta:
        ordering = ["name", "pk"]

    def __str__(self):
        return self.name


class FinanceEntry(models.Model):
    class Kind(models.TextChoices):
        INCOME = "income", "Доход"
        EXPENSE = "expense", "Расход"

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="finance_entries")
    name = models.CharField("Название", max_length=150)
    kind = models.CharField("Тип операции", max_length=10, choices=Kind.choices)
    amount = models.DecimalField("Сумма, ₽", max_digits=14, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])
    date = models.DateField("Дата")
    notes = models.TextField("Примечание", blank=True)

    class Meta:
        ordering = ["-date", "-pk"]

    def __str__(self):
        return self.name


class Task(models.Model):
    class Status(models.TextChoices):
        OPEN = "open", "Открыта"
        DONE = "done", "Выполнена"

    farm = models.ForeignKey(Farm, on_delete=models.CASCADE, related_name="tasks")
    name = models.CharField("Название", max_length=150)
    due_date = models.DateField("Срок")
    status = models.CharField("Статус", max_length=10, choices=Status.choices, default=Status.OPEN)
    notes = models.TextField("Примечание", blank=True)

    class Meta:
        ordering = ["due_date", "pk"]

    def __str__(self):
        return self.name


class Sensor(models.Model):
    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name="sensors", verbose_name="Объект")
    name = models.CharField("Датчик", max_length=100)
    unit = models.CharField("Единица", max_length=30)
    minimum = models.FloatField("Минимум")
    maximum = models.FloatField("Максимум")

    def clean(self):
        super().clean()
        if self.minimum is not None and self.maximum is not None:
            if not math.isfinite(self.minimum) or not math.isfinite(self.maximum) or self.minimum > self.maximum:
                raise ValidationError("Укажите конечные границы, минимум не больше максимума.")

    def __str__(self):
        return self.name


class Reading(models.Model):
    sensor = models.ForeignKey(Sensor, on_delete=models.CASCADE, related_name="readings")
    value = models.FloatField("Показание")
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created", "-pk"]

    def __str__(self):
        return f"{self.sensor}: {self.value}"


class Subsidy(models.Model):
    name = models.CharField("Название", max_length=200)
    category = models.CharField("Направление", max_length=20, choices=Asset.Category.choices)
    description = models.TextField("Условия")
    source = models.URLField("Источник", blank=True)
    deadline = models.DateField("Срок", null=True, blank=True)

    def __str__(self):
        return self.name
