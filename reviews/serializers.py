from rest_framework import serializers
from .models import Submission, Review
from django.contrib.auth import get_user_model

User = get_user_model()

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'reputation']

class SubmissionSerializer(serializers.ModelSerializer):
    submitter = UserSerializer(read_only=True)
    assignee_name = serializers.ReadOnlyField(source='assignee.username')

    class Meta:
        model = Submission
        fields = ['id', 'submitter', 'title', 'code', 'language', 'ticket_type', 'priority', 'assignee', 'assignee_name', 'bounty_points', 'status', 'created_at']

class ReviewSerializer(serializers.ModelSerializer):
    reviewer = UserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = ['id', 'submission', 'reviewer', 'feedback', 'suggested_code', 'is_approved', 'vote_score', 'created_at']
