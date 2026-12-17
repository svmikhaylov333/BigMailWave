from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView
from .models import *
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.views import View
from .service import send_broadcast



class OwnerQuerysetMixin(LoginRequiredMixin):

    def get_queryset(self):
        qs = super().get_queryset()
        u = self.request.user
        if u.is_superuser or u.groups.filter(name='manager').exists():
            return qs
        return qs.filter(owner=u)

    def form_valid(self, form):
        if not form.instance.pk and hasattr(form.instance, 'owner') and not form.instance.owner_id:
            form.instance.owner = self.request.user
        return super().form_valid(form)


class ManagerRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        u = self.request.user
        return u.is_superuser or u.groups.filter(name='manager').exists()

class RecipientListView(OwnerQuerysetMixin, ListView):
    model = Recipient


class RecipientCreateView(OwnerQuerysetMixin, CreateView):
    model = Recipient
    fields =["email", "full_name", "comment"]
    success_url = reverse_lazy("mailer:recipient_list")

class RecipientUpdateView(OwnerQuerysetMixin, UpdateView):
    model = Recipient
    fields = ["email", "full_name", "comment"]
    success_url = reverse_lazy("mailer:recipient_list")


class RecipientDeleteView(OwnerQuerysetMixin, DeleteView):
    model = Recipient
    success_url = reverse_lazy("mailer:recipient_list")




class MessageListView(OwnerQuerysetMixin, ListView):
    model = Message


class MessageCreateView(OwnerQuerysetMixin, CreateView):
    model = Message
    fields = ["subject", "body"]
    success_url = reverse_lazy("mailer:message_list")


class MessageUpdateView(OwnerQuerysetMixin, UpdateView):
    model = Message
    fields = ["subject", "body"]
    success_url = reverse_lazy("mailer:message_list")


class MessageDeleteView(OwnerQuerysetMixin, DeleteView):
    model = Message
    success_url = reverse_lazy("mailer:message_list")



class BroadcastListView(OwnerQuerysetMixin, ListView):
    model = Broadcast

    def get_queryset(self):
        qs = super().get_queryset()
        status = self.request.GET.get("status")
        if status in ["created", "started", "finished", "disabled"]:
            qs = qs.filter(status=status)
        return qs

class BroadcastCreateView(OwnerQuerysetMixin, CreateView):
    model = Broadcast
    fields = ["start_time", "end_time", "message", "recipients"]
    success_url = reverse_lazy("mailer:broadcast_list")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["start_time"].input_formats = ["%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M"]
        form.fields["end_time"].input_formats = ["%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M"]
        return form

class BroadcastUpdateView(OwnerQuerysetMixin, UpdateView):
    model = Broadcast
    fields = ["start_time", "end_time", "message", "recipients"]
    success_url = reverse_lazy("mailer:broadcast_list")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["start_time"].input_formats = ["%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M"]
        form.fields["end_time"].input_formats = ["%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M"]
        return form


class BroadcastDeleteView(OwnerQuerysetMixin, DeleteView):
    model = Broadcast
    success_url = reverse_lazy("mailer:broadcast_list")





class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "mailer/home_page.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        now = timezone.now()

        #кол-во рассылок
        context["total_broadcasts"] = Broadcast.objects.count()
        # кол-во активных рассылок
        context["active_broadcasts"] = Broadcast.objects.filter(start_time__lte=now, end_time__gte=now,).count()
        # получатели
        context["total_recipients"] = Recipient.objects.count()

        return context



class BroadcastSendView(View):
    def post(self, request, pk):
        broadcast = get_object_or_404(Broadcast, pk=pk)
        u = request.user

        if not (u.is_superuser or u.groups.filter(name='manager').exists() or broadcast.owner_id == u.id):
            messages.error(request, "Нет прав на отправку этой рассылки.")
            return redirect("mailer:broadcast_list")

        result = send_broadcast(broadcast)
        if result["error"]:
            messages.error(request, result["error"])
        else:
            messages.success(
                request,
                f"Рассылка отправлена. Успешно: {result['sent']}, ошибок: {result['failed']}."
            )

        return redirect("mailer:broadcast_list")