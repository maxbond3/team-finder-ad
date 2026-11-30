from django import forms

from users.validators import validate_github_url

from .models import Project


class ProjectForm(forms.ModelForm):
    STATUS_CHOICES = [(Project.Status.OPEN, "Открыт"), (Project.Status.CLOSED, "Закрыт")]

    status = forms.ChoiceField(label="Статус", choices=STATUS_CHOICES)

    class Meta:
        model = Project
        fields = ("name", "description", "github_url", "status")

    def clean_github_url(self):
        return validate_github_url(self.cleaned_data.get("github_url", ""))
