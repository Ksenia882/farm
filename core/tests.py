from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Record


class RecordTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username="farmer", password="test-password")
        self.other = get_user_model().objects.create_user(username="other", password="test-password")
        self.record = Record.objects.create(owner=self.user, section="animals", name="Коровы", quantity=2)
        self.foreign = Record.objects.create(owner=self.other, section="animals", name="Куры", quantity=10)

    def test_login_required(self):
        response = self.client.get(reverse("home"))
        self.assertRedirects(response, "/login/?next=/")

    def test_listing_only_shows_own_records(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("listing", args=["animals"]))
        self.assertContains(response, "Коровы")
        self.assertNotContains(response, "Куры")

    def test_create_record(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("add", args=["crops"]), {
            "name": "Картофель", "quantity": "5", "unit": "га",
        })
        self.assertRedirects(response, reverse("listing", args=["crops"]))
        self.assertTrue(Record.objects.filter(owner=self.user, section="crops", name="Картофель").exists())

    def test_foreign_record_cannot_be_edited_or_deleted(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("edit", args=["animals", self.foreign.pk])).status_code, 404)
        self.assertEqual(self.client.post(reverse("delete", args=[self.foreign.pk])).status_code, 404)
        self.assertTrue(Record.objects.filter(pk=self.foreign.pk).exists())

    def test_edit_and_delete(self):
        self.client.force_login(self.user)
        self.client.post(reverse("edit", args=["animals", self.record.pk]), {"name": "Коровы", "quantity": "3"})
        self.record.refresh_from_db()
        self.assertEqual(self.record.quantity, 3)
        self.client.post(reverse("delete", args=[self.record.pk]))
        self.assertFalse(Record.objects.filter(pk=self.record.pk).exists())

    def test_invalid_section_and_negative_quantity(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("listing", args=["unknown"])).status_code, 404)
        response = self.client.post(reverse("add", args=["equipment"]), {"name": "Трактор", "quantity": "-1"})
        self.assertContains(response, "Количество не может быть отрицательным")
        self.assertFalse(Record.objects.filter(name="Трактор").exists())
