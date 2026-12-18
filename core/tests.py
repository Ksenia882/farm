from datetime import timedelta
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient
from .models import Farm, Membership, Asset, Sensor, Reading, Task, FinanceEntry, Subsidy


class FarmApiTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user("owner", password="test-password-123")
        self.manager = User.objects.create_user("manager", password="test-password-123")
        self.viewer = User.objects.create_user("viewer", password="test-password-123")
        self.other = User.objects.create_user("other", password="test-password-123")
        self.farm = Farm.objects.create(owner=self.owner)
        self.other_farm = Farm.objects.create(owner=self.other)
        Membership.objects.create(farm=self.farm, user=self.manager, role="manager")
        Membership.objects.create(farm=self.farm, user=self.viewer, role="viewer")
        self.asset = Asset.objects.create(farm=self.farm, category="animals", name="Коровы", quantity=2)
        self.foreign = Asset.objects.create(farm=self.other_farm, category="animals", name="Куры", quantity=10)
        self.client = APIClient()

    def login_as(self, user):
        self.client.force_authenticate(user)

    def test_authentication_required(self):
        self.assertIn(self.client.get("/api/assets/").status_code, [401, 403])

    def test_session_login_and_csrf(self):
        client = APIClient(enforce_csrf_checks=True)
        self.assertEqual(client.post("/api/session/login/", {"username": "owner", "password": "test-password-123"}, format="json").status_code, 403)
        token = client.get("/api/session/csrf/").json()["csrfToken"]
        response = client.post("/api/session/login/", {"username": "owner", "password": "test-password-123"}, format="json", HTTP_X_CSRFTOKEN=token)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(client.get("/api/me/").json()["role"], "owner")
        token = client.get("/api/session/csrf/").json()["csrfToken"]
        self.assertEqual(client.post("/api/session/logout/", HTTP_X_CSRFTOKEN=token).status_code, 204)

    def test_scope_and_roles(self):
        self.login_as(self.viewer)
        rows = self.client.get("/api/assets/").json()
        self.assertEqual([r["id"] for r in rows], [self.asset.pk])
        self.assertEqual(self.client.post("/api/assets/", {"category": "crops", "name": "Поле"}, format="json").status_code, 403)
        self.assertEqual(self.client.get(f"/api/assets/{self.foreign.pk}/").status_code, 404)
        self.login_as(self.manager)
        self.assertEqual(self.client.patch(f"/api/assets/{self.asset.pk}/", {"quantity": 3}, format="json").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/assets/{self.foreign.pk}/").status_code, 404)
        self.assertEqual(self.client.get("/api/members/").status_code, 403)

    def test_asset_crud_validation_and_search(self):
        self.login_as(self.owner)
        self.assertEqual(self.client.post("/api/assets/", {"category": "crops", "name": "Поле", "quantity": -1}, format="json").status_code, 400)
        response = self.client.post("/api/assets/", {"category": "crops", "name": "Картофель", "quantity": 5}, format="json")
        self.assertEqual(response.status_code, 201)
        pk = response.json()["id"]
        self.assertEqual(len(self.client.get("/api/assets/?category=crops&q=Картофель").json()), 1)
        self.assertEqual(self.client.patch(f"/api/assets/{pk}/", {"quantity": 6}, format="json").status_code, 200)
        self.assertEqual(self.client.delete(f"/api/assets/{pk}/").status_code, 204)

    def test_sensor_workflow_and_alerts(self):
        self.login_as(self.owner)
        payload = {"asset": self.asset.pk, "name": "Температура", "unit": "°C", "minimum": 15, "maximum": 30}
        self.assertEqual(self.client.post("/api/sensors/", {**payload, "minimum": 40}, format="json").status_code, 400)
        self.assertEqual(self.client.post("/api/sensors/", {**payload, "asset": self.foreign.pk}, format="json").status_code, 400)
        response = self.client.post("/api/sensors/", payload, format="json")
        self.assertEqual(response.status_code, 201)
        sensor = response.json()["id"]
        self.assertEqual(self.client.post("/api/readings/", {"sensor": sensor, "value": 32}, format="json").status_code, 201)
        self.assertEqual(len(self.client.get("/api/alerts/").json()), 1)
        self.client.post("/api/readings/", {"sensor": sensor, "value": 20}, format="json")
        self.assertEqual(self.client.get("/api/alerts/").json(), [])

    def test_task_completion_and_finance(self):
        self.login_as(self.manager)
        response = self.client.post("/api/tasks/", {"name": "Проверка", "due_date": str(timezone.localdate() - timedelta(days=1))}, format="json")
        pk = response.json()["id"]
        self.assertEqual(len(self.client.get("/api/alerts/").json()), 1)
        self.assertEqual(self.client.post(f"/api/tasks/{pk}/complete/", format="json").status_code, 200)
        self.assertEqual(self.client.get("/api/alerts/").json(), [])
        for kind, amount in [("income", 100), ("expense", 30)]:
            self.assertEqual(self.client.post("/api/finance/", {"name": kind, "kind": kind, "amount": amount, "date": str(timezone.localdate())}, format="json").status_code, 201)
        self.assertEqual(self.client.get("/api/finance/summary/").json()["balance"], "70")

    def test_subsidy_filter_and_read_only(self):
        Subsidy.objects.create(name="Программа", category="animals", description="Условия")
        Subsidy.objects.create(name="Другая", category="crops", description="Условия")
        self.login_as(self.viewer)
        self.assertEqual(len(self.client.get("/api/subsidies/").json()), 1)
        self.assertEqual(self.client.post("/api/subsidies/", {}, format="json").status_code, 405)

    def test_owner_can_manage_members(self):
        new = get_user_model().objects.create_user("new")
        self.login_as(self.owner)
        response = self.client.post("/api/members/", {"username": new.username, "role": "viewer"}, format="json")
        self.assertEqual(response.status_code, 201)
        pk = response.json()["id"]
        self.assertEqual(self.client.patch(f"/api/members/{pk}/", {"role": "manager"}, format="json").status_code, 200)
        self.assertEqual(self.client.put(f"/api/members/{pk}/", {"role": "viewer"}, format="json").status_code, 200)
        self.assertEqual(self.client.put(f"/api/members/{pk}/", {"username": "other", "role": "viewer"}, format="json").status_code, 400)
        self.assertEqual(self.client.delete(f"/api/members/{pk}/").status_code, 204)
