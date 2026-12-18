import getpass
import os
from datetime import timedelta
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone
from core.models import Farm, Membership, Asset, FinanceEntry, Task, Sensor, Reading, Subsidy


class Command(BaseCommand):
    help = "Создать три демонстрационные учётные записи и примеры данных."

    @transaction.atomic
    def handle(self, *args, **options):
        User = get_user_model()
        names = ["demo_owner", "demo_manager", "demo_viewer"]
        existing = list(User.objects.filter(username__in=names).values_list("username", flat=True))
        if existing:
            raise CommandError("Демо-логины уже существуют. Данные не изменены. Используйте существующие записи или удалите демо-аккаунты вручную.")
        password = os.environ.get("DEMO_PASSWORD") or getpass.getpass("Пароль для трёх новых демо-аккаунтов: ")
        try:
            validate_password(password, User(username=names[0]))
        except ValidationError as exc:
            raise CommandError(" ".join(exc.messages)) from exc
        users = [User.objects.create_user(username=n, password=password) for n in names]
        farm = Farm.objects.create(owner=users[0], name="Учебное хозяйство")
        Membership.objects.create(farm=farm, user=users[1], role="manager")
        Membership.objects.create(farm=farm, user=users[2], role="viewer")
        poultry = Asset.objects.create(farm=farm, category="animals", name="Куры", location="Птичник", quantity=120, unit="гол.")
        Asset.objects.create(farm=farm, category="animals", name="Коровы", location="Коровник", quantity=2, unit="гол.")
        Asset.objects.create(farm=farm, category="crops", name="Картофель", location="Поле 1", quantity=5, unit="га")
        Asset.objects.create(farm=farm, category="equipment", name="Трактор", location="Гараж", quantity=1, unit="шт.")
        Asset.objects.create(farm=farm, category="stock", name="Картофель", location="Склад", quantity=2400, unit="кг")
        today = timezone.localdate()
        FinanceEntry.objects.create(farm=farm, name="Продажа картофеля", kind="income", amount=18000, date=today)
        FinanceEntry.objects.create(farm=farm, name="Корм", kind="expense", amount=3500, date=today)
        Task.objects.create(farm=farm, name="Проверить птичник", due_date=today)
        sensor = Sensor.objects.create(asset=poultry, name="Температура", unit="°C", minimum=15, maximum=30)
        Reading.objects.create(sensor=sensor, value=32)
        Subsidy.objects.create(name="Учебный пример поддержки растениеводства", category="crops",
                               description="Вымышленная запись для демонстрации каталога. Условия реальных программ уточняются отдельно.")
        self.stdout.write(self.style.SUCCESS("Созданы demo_owner, demo_manager, demo_viewer. Используйте введённый пароль."))
