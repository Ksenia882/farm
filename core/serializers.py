import math
from django.contrib.auth import get_user_model
from rest_framework import serializers
from .models import Farm, Membership, Asset, FinanceEntry, Task, Sensor, Reading, Subsidy


class AssetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Asset
        fields = ["id", "category", "name", "location", "quantity", "unit", "date", "notes"]


class FinanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinanceEntry
        fields = ["id", "name", "kind", "amount", "date", "notes"]


class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["id", "name", "due_date", "status", "notes"]
        read_only_fields = ["status"]


class SensorSerializer(serializers.ModelSerializer):
    asset_name = serializers.CharField(source="asset.name", read_only=True)

    class Meta:
        model = Sensor
        fields = ["id", "asset", "asset_name", "name", "unit", "minimum", "maximum"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["asset"].queryset = Asset.objects.filter(farm=self.context["farm"])

    def validate(self, attrs):
        lo = attrs.get("minimum", getattr(self.instance, "minimum", None))
        hi = attrs.get("maximum", getattr(self.instance, "maximum", None))
        if lo is None or hi is None or not math.isfinite(lo) or not math.isfinite(hi) or lo > hi:
            raise serializers.ValidationError("Границы должны быть конечными, минимум не больше максимума.")
        return attrs


class ReadingSerializer(serializers.ModelSerializer):
    sensor_name = serializers.CharField(source="sensor.name", read_only=True)
    unit = serializers.CharField(source="sensor.unit", read_only=True)
    in_range = serializers.SerializerMethodField()

    class Meta:
        model = Reading
        fields = ["id", "sensor", "sensor_name", "value", "unit", "created", "in_range"]
        read_only_fields = ["created"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["sensor"].queryset = Sensor.objects.filter(asset__farm=self.context["farm"])

    def validate_value(self, value):
        if not math.isfinite(value):
            raise serializers.ValidationError("Укажите конечное число.")
        return value

    def get_in_range(self, obj):
        return obj.sensor.minimum <= obj.value <= obj.sensor.maximum


class SubsidySerializer(serializers.ModelSerializer):
    class Meta:
        model = Subsidy
        fields = ["id", "name", "category", "description", "source", "deadline"]


class MembershipSerializer(serializers.ModelSerializer):
    username = serializers.CharField(write_only=True)
    member_name = serializers.CharField(source="user.username", read_only=True)

    class Meta:
        model = Membership
        fields = ["id", "username", "member_name", "role"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance is not None:
            self.fields["username"].required = False

    def validate_username(self, value):
        if self.instance is not None:
            if value != self.instance.user.username:
                raise serializers.ValidationError("Логин назначения нельзя изменить.")
            return self.instance.user
        user = get_user_model().objects.filter(username=value, is_active=True).first()
        if not user:
            raise serializers.ValidationError("Активный пользователь не найден.")
        if Farm.objects.filter(owner=user).exists() or Membership.objects.filter(user=user).exists():
            raise serializers.ValidationError("Пользователь уже связан с хозяйством.")
        return user

    def create(self, validated_data):
        user = validated_data.pop("username")
        return Membership.objects.create(user=user, **validated_data)

    def update(self, instance, validated_data):
        validated_data.pop("username", None)
        return super().update(instance, validated_data)
