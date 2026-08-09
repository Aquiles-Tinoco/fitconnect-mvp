from django.shortcuts import get_object_or_404, redirect, render
from .forms import EventForm, RegistrationForm
from .models import Event, Notification
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib import messages

def register_event(request):
    if request.method == "POST":
        form = RegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect("events:event_list")
    else:
        form = RegistrationForm()

    context = {
        "form": form,
    }

    return render(
        request,
        "registration/register.html",
        context,
    )


def event_list(request):
    events = Event.objects.all()

    context = {
        "events": events,
    }

    return render(
        request,
        "events/event_list.html",
        context,
    )

@login_required
def create_event(request):
    if request.method == "POST":
        form = EventForm(request.POST)

        if form.is_valid():
            event = form.save(commit=False)
            event.organiser = request.user
            event.save()

            return redirect("events:event_list")
    else:
        form = EventForm()

    context = {
        "form": form,
    }

    return render(
        request,
        "events/event_form.html",
        context,
    )
@login_required
def toggle_rsvp(request, event_id):
    event = get_object_or_404(Event, id=event_id)

    if request.method != "POST":
        return redirect("events:event_list")

    if request.user in event.participants.all():
        event.participants.remove(request.user)

        Notification.objects.create(
            recipient=request.user,
            event=event,
            message=f"Your RSVP for '{event.title}' has been cancelled.",
        )

        messages.success(request, "Your RSVP has been cancelled.")

    elif event.is_full:
        messages.error(request, "This event is full.")

    else:
        event.participants.add(request.user)

        Notification.objects.create(
            recipient=request.user,
            event=event,
            message=f"You have joined '{event.title}'.",
        )

        messages.success(request, "You have joined the event.")

    return redirect("events:event_list")

@login_required
def notification_list(request):
    notifications = Notification.objects.filter(
        recipient=request.user
    ).order_by("-created_at")

    return render(
        request,
        "events/notification_list.html",
        {
            "notifications": notifications,
        },
    )