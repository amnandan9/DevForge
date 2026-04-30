from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import get_user_model
from django.db.models import Q
from .models import Message
from django.http import JsonResponse
import json

User = get_user_model()

@login_required
def inbox_view(request):
    # Get all unique users this user has chatted with
    sent_to = Message.objects.filter(sender=request.user).values_list('recipient', flat=True)
    received_from = Message.objects.filter(recipient=request.user).values_list('sender', flat=True)
    
    chat_user_ids = set(list(sent_to) + list(received_from))
    if request.user.id in chat_user_ids:
        chat_user_ids.remove(request.user.id)
        
    chat_users = User.objects.filter(id__in=chat_user_ids)
    
    return render(request, 'messaging/inbox.html', {'chat_users': chat_users})

@login_required
def chat_detail_view(request, username):
    other_user = get_object_or_404(User, username=username)
    messages = Message.objects.filter(
        (Q(sender=request.user) & Q(recipient=other_user)) |
        (Q(sender=other_user) & Q(recipient=request.user))
    ).order_by('created_at')
    
    # Mark as read
    Message.objects.filter(sender=other_user, recipient=request.user, is_read=False).update(is_read=True)
    
    return render(request, 'messaging/chat.html', {
        'other_user': other_user,
        'chat_messages': messages
    })

@login_required
def send_message_api(request, username):
    if request.method == 'POST':
        recipient = get_object_or_404(User, username=username)
        try:
            data = json.loads(request.body)
            body = data.get('body')
            if body:
                msg = Message.objects.create(sender=request.user, recipient=recipient, body=body)
                return JsonResponse({
                    'status': 'success',
                    'message': {
                        'body': msg.body,
                        'created_at': msg.created_at.strftime('%Y-%m-%d %H:%M'),
                        'sender': msg.sender.username
                    }
                })
        except:
            pass
    return JsonResponse({'status': 'error'}, status=400)
