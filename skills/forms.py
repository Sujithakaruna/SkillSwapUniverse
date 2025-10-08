from django import forms
from .models import SkillPost

class SkillPostForm(forms.ModelForm):
    class Meta:
        model = SkillPost
        fields = ("kind","title","description","tags","location","availability","price")
        widgets = {
            "kind": forms.Select(attrs={"class": "form-select"}),
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "tags": forms.TextInput(attrs={"class": "form-control"}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "availability": forms.TextInput(attrs={"class": "form-control"}),
            "price": forms.NumberInput(attrs={
    "class":"form-control","step":"0.01","min":"0","placeholder":"e.g., 499.00"
}),


        }
    def clean(self):
        cleaned = super().clean()
        kind = cleaned.get("kind")
        if kind == "want":
            cleaned["price"] = None  # strip price for wants
        return cleaned
