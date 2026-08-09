from django.urls import path

from . import views


app_name = "events"

urlpatterns = [
    path("", views.event_list, name="event_list"),
    path("create/", views.create_event, name="create_event"),
    path("register/", views.register_event, name="register_event"),
    path(
    "event/<int:event_id>/rsvp/",
    views.toggle_rsvp,
    name="toggle_rsvp",
    
),path(
    "notifications/",
    views.notification_list,
    name="notification_list",
),
]
