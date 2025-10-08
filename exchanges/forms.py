from django import forms
from .models import ExchangeRequest, Message
from .models import Review

class ExchangeRequestCreateForm(forms.ModelForm):
    class Meta:
        model = ExchangeRequest
        fields = ("initial_message",)
        widgets = {
            "initial_message": forms.Textarea(attrs={
                "class": "form-control", "rows": 4, "placeholder": "Say hello and what you can offer…"
            })
        }

class MessageForm(forms.ModelForm):
    class Meta:
        model = Message
        fields = ("body",)
        widgets = {
            "body": forms.Textarea(attrs={"class":"form-control","rows":2,"placeholder":"Write a message…"})
        }

# NEW
class ScheduleForm(forms.Form):
    date = forms.DateField(
        widget=forms.DateInput(attrs={"class":"form-control","type":"date"})
    )
    time = forms.TimeField(
        widget=forms.TimeInput(attrs={"class":"form-control","type":"time"})
    )
    duration_minutes = forms.IntegerField(
        initial=60,
        min_value=15,
        max_value=180,
        widget=forms.NumberInput(attrs={"class":"form-control"})
    )
class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ("rating", "comment")
        widgets = {
            "rating": forms.Select(attrs={"class": "form-select"}),
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 3, "placeholder": "Optional comment"}),
        }