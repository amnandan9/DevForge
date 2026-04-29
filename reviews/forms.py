from django import forms
from .models import Submission, Review

class SubmissionForm(forms.ModelForm):
    class Meta:
        model = Submission
        fields = ['title', 'code', 'language', 'bounty_points']

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['feedback', 'suggested_code']
