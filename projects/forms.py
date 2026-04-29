from django import forms
from .models import Project, CollabRequest

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['title', 'description', 'stage', 'demo_link', 'repo_link', 'tags', 'looking_for_collab']

class CollabRequestForm(forms.ModelForm):
    class Meta:
        model = CollabRequest
        fields = ['message']
