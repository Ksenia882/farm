from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("section/<str:section>/", views.listing, name="listing"),
    path("section/<str:section>/add/", views.edit, name="add"),
    path("section/<str:section>/<int:pk>/edit/", views.edit, name="edit"),
    path("delete/<int:pk>/", views.delete, name="delete"),
]
