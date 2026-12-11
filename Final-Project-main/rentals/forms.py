from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

from .models import UserProfile

class RegistrationForm(UserCreationForm):
    # Require the user to enter a phone number.
    phone_number = forms.CharField(
        max_length=20,
        required=True,
        label="Phone Number",
        help_text="Enter your phone number."
    )

    class Meta:
        model = User
        fields = ("username", "phone_number")

    def save(self, commit=True):
        # Create the user using Django's secure password system.
        user = super().save(commit=False)

        if commit:
            user.save()

            # Save the phone number in the user's profile.
            UserProfile.objects.create(
                user=user,
                phone_number=self.cleaned_data["phone_number"]
            )

        return user
