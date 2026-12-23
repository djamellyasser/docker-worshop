from django import forms
from django.db.models import F

from .models import Task


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ["title", "description", "priority", "status", "due_date"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "e.g. Review workshop notes"}),
            "description": forms.Textarea(attrs={"rows": 4}),
            "due_date": forms.DateInput(format="%Y-%m-%d", attrs={"type": "date"}),
        }


SORT_OPTIONS = [
    ("newest", "Newest first"),
    ("oldest", "Oldest first"),
    ("due", "Due date"),
]
SORT_FIELDS = {
    "newest": ("-created_at", "-pk"),
    "oldest": ("created_at", "pk"),
    "due": (F("due_date").asc(nulls_last=True), "-created_at", "-pk"),
}


class TaskFilterForm(forms.Form):
    q = forms.CharField(
        label="Search by title",
        required=False,
        max_length=200,
        widget=forms.TextInput(attrs={"type": "search", "placeholder": "Search tasks…"}),
    )
    status = forms.ChoiceField(choices=[("", "All statuses"), *Task.Status.choices], required=False)
    priority = forms.ChoiceField(
        choices=[("", "All priorities"), *Task.Priority.choices], required=False
    )
    sort = forms.ChoiceField(choices=SORT_OPTIONS, required=False)
