from django import forms

from .models import UserProfile
from accounts.models import AccountType


class OnboardingForm(forms.ModelForm):
    account_type = forms.ModelChoiceField(
        queryset=AccountType.objects.all(),
        empty_label="Select Account Type",
        widget=forms.Select(
            attrs={
                "class": "select select-bordered w-full"
            }
        )
    )

    date_of_birth = forms.DateField(
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": "input input-bordered w-full"
            }
        )
    )

    class Meta:
        model = UserProfile

        fields = [
            "first_name",
            "last_name",
            "phone_number",
            "date_of_birth",
            "address",
            "city",
            "state",
            "country",
            "postal_code",
        ]

        widgets = {
            "first_name": forms.TextInput(attrs={
                "class": "input input-bordered w-full"
            }),

            "last_name": forms.TextInput(attrs={
                "class": "input input-bordered w-full"
            }),

            "phone_number": forms.TextInput(attrs={
                "class": "input input-bordered w-full"
            }),

            "address": forms.Textarea(attrs={
                "class": "textarea textarea-bordered w-full",
                "rows": 3
            }),

            "city": forms.TextInput(attrs={
                "class": "input input-bordered w-full"
            }),

            "state": forms.TextInput(attrs={
                "class": "input input-bordered w-full"
            }),

            "country": forms.TextInput(attrs={
                "class": "input input-bordered w-full"
            }),

            "postal_code": forms.TextInput(attrs={
                "class": "input input-bordered w-full"
            }),
        }

    def clean_phone_number(self):
        phone = self.cleaned_data["phone_number"]

        if len(phone) < 10:
            raise forms.ValidationError(
                "Enter a valid phone number."
            )

        return phone