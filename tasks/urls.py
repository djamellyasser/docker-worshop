from django.urls import path

from . import views

app_name = "tasks"
urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("tasks/new/", views.create_task, name="create"),
    path("tasks/<int:pk>/edit/", views.edit_task, name="edit"),
    path("tasks/<int:pk>/status/", views.update_status, name="status"),
    path("tasks/<int:pk>/delete/", views.delete_task, name="delete"),
]
