from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from .models import *



class RecipientListView(ListView):
    model = Recipient


class RecipientCreateView(CreateView):
    model = Recipient
    fields =["email", "full_name", "comment"]
    success_url = reverse_lazy("mailer:recipient_list")

class RecipientUpdateView(UpdateView):
    model = Recipient
    fields = ["email", "full_name", "comment"]
    success_url = reverse_lazy("mailer:recipient_list")


class RecipientDeleteView(DeleteView):
    model = Recipient
    success_url = reverse_lazy("mailer:recipient_list")





class MessageListView(ListView):
    model = Message


class MessageCreateView(CreateView):
    model = Message
    fields = ["subject", "body"]
    success_url = reverse_lazy("mailer:message_list")


class MessageUpdateView(UpdateView):
    model = Message
    fields = ["subject", "body"]
    success_url = reverse_lazy("mailer:message_list")


class MessageDeleteView(DeleteView):
    model = Message
    success_url = reverse_lazy("mailer:message_list")



class BroadcastListView(ListView):
    model = Broadcast


class BroadcastCreateView(CreateView):
    model = Broadcast
    fields = ["start_time", "end_time", "message", "recipients"]
    success_url = reverse_lazy("mailer:broadcast_list")


class BroadcastUpdateView(UpdateView):
    model = Broadcast
    fields = ["start_time", "end_time", "message", "recipients"]
    success_url = reverse_lazy("mailer:broadcast_list")


class BroadcastDeleteView(DeleteView):
    model = Broadcast
    success_url = reverse_lazy("mailer:broadcast_list")



