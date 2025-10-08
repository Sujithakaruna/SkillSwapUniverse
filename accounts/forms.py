from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model
from .models import Profile
User = get_user_model()

class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text="We’ll never share your email.")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        if commit:
            user.save()
        return user
class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ("avatar", "skills", "bio",
                  "location", "availability",
                  "website", "linkedin", "github")
        widgets = {
            "skills": forms.TextInput(attrs={"class": "form-control", "placeholder": "e.g., Python, Django, Guitar"}),
            "bio": forms.Textarea(attrs={"rows": 3, "class": "form-control", "placeholder": "Tell others about you"}),
            "location": forms.TextInput(attrs={"class": "form-control", "placeholder": "City / Online"}),
            "availability": forms.TextInput(attrs={"class": "form-control", "placeholder": "Weekends, Evenings…"}),
            "website": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://"}),
            "linkedin": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://linkedin.com/in/…"}),
            "github": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://github.com/…"}),
        }