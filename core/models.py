from django.conf import settings
from django.db import models


class Record(models.Model):
    """Запись об объекте хозяйства. У каждой записи есть владелец."""

    class Section(models.TextChoices):
        ANIMALS = "animals", "Животноводство"
        CROPS = "crops", "Растениеводство"
        EQUIPMENT = "equipment", "Техника"

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    section = models.CharField("Раздел", max_length=20, choices=Section.choices)
    name = models.CharField("Название", max_length=150)
    location = models.CharField("Место / категория", max_length=150, blank=True)
    quantity = models.DecimalField("Количество", max_digits=12, decimal_places=2, default=0)
    unit = models.CharField("Единица измерения", max_length=30, blank=True)
    date = models.DateField("Дата", null=True, blank=True)
    notes = models.TextField("Примечание", blank=True)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["name", "pk"]
