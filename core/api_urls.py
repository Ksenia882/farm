from django.urls import include, path
from rest_framework.routers import DefaultRouter
from . import api

router = DefaultRouter()
router.register("assets", api.AssetViewSet, basename="asset")
router.register("finance", api.FinanceViewSet, basename="finance")
router.register("tasks", api.TaskViewSet, basename="task")
router.register("sensors", api.SensorViewSet, basename="sensor")
router.register("readings", api.ReadingViewSet, basename="reading")
router.register("subsidies", api.SubsidyViewSet, basename="subsidy")
router.register("members", api.MembershipViewSet, basename="member")

urlpatterns = [
    path("session/csrf/", api.CsrfView.as_view()),
    path("session/login/", api.LoginView.as_view()),
    path("session/logout/", api.LogoutView.as_view()),
    path("me/", api.MeView.as_view()),
    path("alerts/", api.AlertsView.as_view()),
    path("", include(router.urls)),
]
