from django import forms
from .models import DevLog

class DevLogForm(forms.ModelForm):
    class Meta:
        model = DevLog
        fields = ['content', 'mood', 'hours', 'tags']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }
