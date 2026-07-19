from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django import forms
from .models import Event


class EventForm(forms.ModelForm):
    class Meta:
        model = Event

        fields = [
            "title",
            "description",
            "location",
            "date",
            "capacity",
        ]

        widgets = {
            "date": forms.DateTimeInput(
                attrs={"type": "datetime-local"}
            ),
        }

    def clean_capacity(self):
        capacity = self.cleaned_data["capacity"]

        if capacity < 1:
            raise forms.ValidationError(
                "The event capacity must be at least one."
            )

        return capacity
    
class RegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = [
            "username",
            "email",
            "password1",
            "password2",
        ]