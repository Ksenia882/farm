from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from core.models import Record


class Command(BaseCommand):
    help = "Добавить учебные записи существующему пользователю."

    def add_arguments(self, parser):
        parser.add_argument("username")

    def handle(self, *args, **options):
        try:
            owner = get_user_model().objects.get(username=options["username"])
        except get_user_model().DoesNotExist as exc:
            raise CommandError("Пользователь не найден. Сначала создайте его.") from exc

        examples = [
            ("animals", "Коровы", "Коровник", 2, "гол."),
            ("animals", "Куры", "Птичник", 120, "гол."),
            ("crops", "Картофель", "Поле 1", 5, "га"),
            ("equipment", "Трактор", "Гараж", 1, "шт."),
        ]
        for section, name, location, quantity, unit in examples:
            Record.objects.get_or_create(
                owner=owner, section=section, name=name,
                defaults={"location": location, "quantity": quantity, "unit": unit},
            )
        self.stdout.write(self.style.SUCCESS("Учебные записи готовы."))
