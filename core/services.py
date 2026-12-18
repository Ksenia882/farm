from django.db import transaction
from django.utils import timezone
from .models import Farm, Membership, Sensor, Task


@transaction.atomic
def farm_access(user):
    """Вернуть хозяйство и роль. Новому владельцу создаётся пустое хозяйство."""
    owned = Farm.objects.filter(owner=user).first()
    if owned:
        return owned, "owner"
    membership = Membership.objects.select_related("farm").filter(user=user).first()
    if membership:
        return membership.farm, membership.role
    farm, _ = Farm.objects.get_or_create(owner=user)
    return farm, "owner"


def active_alerts(farm):
    alerts = []
    for sensor in Sensor.objects.filter(asset__farm=farm).select_related("asset"):
        reading = sensor.readings.first()
        if reading and not sensor.minimum <= reading.value <= sensor.maximum:
            alerts.append({"type": "sensor", "id": sensor.pk,
                           "message": f"{sensor.asset}: {sensor.name} — {reading.value} {sensor.unit}, вне нормы"})
    for task in Task.objects.filter(farm=farm, status=Task.Status.OPEN, due_date__lte=timezone.localdate()):
        alerts.append({"type": "task", "id": task.pk, "message": f"Задача: {task.name} — наступил срок"})
    return alerts
