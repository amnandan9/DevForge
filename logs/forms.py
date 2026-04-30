from django import forms
from .models import DevLog

class DevLogForm(forms.ModelForm):
    created_at = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date'}))
    
    class Meta:
        model = DevLog
        fields = ['content', 'mood', 'hours', 'tags', 'created_at']
        widgets = {
            'content': forms.Textarea(attrs={'rows': 4}),
        }
