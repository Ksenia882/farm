from decimal import Decimal
from django.contrib.auth import authenticate, login, logout
from django.db.models import Sum
from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect, ensure_csrf_cookie
from rest_framework import mixins, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from .models import Asset, FinanceEntry, Task, Sensor, Reading, Subsidy, Membership
from .serializers import (AssetSerializer, FinanceSerializer, TaskSerializer, SensorSerializer,
                          ReadingSerializer, SubsidySerializer, MembershipSerializer)
from .services import farm_access, active_alerts


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CsrfView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response({"csrfToken": get_token(request)})


@method_decorator(csrf_protect, name="dispatch")
class LoginView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request):
        user = authenticate(request, username=request.data.get("username"), password=request.data.get("password"))
        if user is None:
            return Response({"detail": "Неверный логин или пароль."}, status=status.HTTP_400_BAD_REQUEST)
        login(request, user)
        farm_access(user)
        return Response({"detail": "Вход выполнен."})


class LogoutView(APIView):
    def post(self, request):
        logout(request)
        return Response(status=status.HTTP_204_NO_CONTENT)


class MeView(APIView):
    def get(self, request):
        farm, role = farm_access(request.user)
        return Response({"username": request.user.username, "farm": farm.name, "role": role,
                         "is_staff": request.user.is_staff})


class FarmPermission(permissions.BasePermission):
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        _, role = farm_access(request.user)
        return request.method in permissions.SAFE_METHODS or role in ("owner", "manager")


class ScopedViewSet(viewsets.ModelViewSet):
    permission_classes = [FarmPermission]

    @property
    def farm(self):
        return farm_access(self.request.user)[0]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["farm"] = self.farm
        return context

    def perform_create(self, serializer):
        serializer.save(farm=self.farm)


class AssetViewSet(ScopedViewSet):
    serializer_class = AssetSerializer

    def get_queryset(self):
        qs = Asset.objects.filter(farm=self.farm)
        category = self.request.query_params.get("category")
        if category:
            qs = qs.filter(category=category)
        query = self.request.query_params.get("q", "").strip()
        if query:
            qs = qs.filter(name__icontains=query)
        return qs


class FinanceViewSet(ScopedViewSet):
    serializer_class = FinanceSerializer

    def get_queryset(self):
        return FinanceEntry.objects.filter(farm=self.farm)

    @action(detail=False, methods=["get"])
    def summary(self, request):
        qs = self.get_queryset()
        income = qs.filter(kind="income").aggregate(n=Sum("amount"))["n"] or Decimal("0")
        expense = qs.filter(kind="expense").aggregate(n=Sum("amount"))["n"] or Decimal("0")
        return Response({"income": str(income), "expense": str(expense), "balance": str(income - expense)})


class TaskViewSet(ScopedViewSet):
    serializer_class = TaskSerializer

    def get_queryset(self):
        return Task.objects.filter(farm=self.farm)

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        task = self.get_object()
        task.status = Task.Status.DONE
        task.save(update_fields=["status"])
        return Response(self.get_serializer(task).data)


class SensorViewSet(ScopedViewSet):
    serializer_class = SensorSerializer

    def get_queryset(self):
        return Sensor.objects.filter(asset__farm=self.farm).select_related("asset")

    def perform_create(self, serializer):
        serializer.save()


class ReadingViewSet(mixins.ListModelMixin, mixins.RetrieveModelMixin, mixins.CreateModelMixin,
                     viewsets.GenericViewSet):
    serializer_class = ReadingSerializer
    permission_classes = [FarmPermission]

    @property
    def farm(self):
        return farm_access(self.request.user)[0]

    def get_serializer_context(self):
        context = super().get_serializer_context()
        context["farm"] = self.farm
        return context

    def get_queryset(self):
        qs = Reading.objects.filter(sensor__asset__farm=self.farm).select_related("sensor")
        sensor = self.request.query_params.get("sensor")
        return qs.filter(sensor_id=sensor) if sensor and sensor.isdigit() else qs


class SubsidyViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = SubsidySerializer

    def get_queryset(self):
        farm, _ = farm_access(self.request.user)
        categories = Asset.objects.filter(farm=farm).values_list("category", flat=True).distinct()
        return Subsidy.objects.filter(category__in=categories).order_by("deadline", "name")


class MembershipViewSet(ScopedViewSet):
    serializer_class = MembershipSerializer

    def get_permissions(self):
        return [permissions.IsAuthenticated(), OwnerOnly()]

    def get_queryset(self):
        return Membership.objects.filter(farm=self.farm).select_related("user")


class OwnerOnly(permissions.BasePermission):
    def has_permission(self, request, view):
        return farm_access(request.user)[1] == "owner"


class AlertsView(APIView):
    def get(self, request):
        farm, _ = farm_access(request.user)
        return Response(active_alerts(farm))
