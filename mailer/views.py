from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, TemplateView
from .models import *
from django.contrib import messages
from django.shortcuts import redirect, get_object_or_404
from django.views import View
from .service import send_broadcast
from django.core.cache import cache
from django.utils import timezone


class OwnerQuerysetMixin(LoginRequiredMixin):
    def get_queryset(self):
        qs = super().get_queryset()
        u = self.request.user
        if u.is_superuser or u.groups.filter(name='manager').exists():
            return qs
        return qs.filter(owner=u)

    def form_valid(self, form):
        instance = getattr(form, "instance", None)
        if instance is not None and not instance.pk and hasattr(instance, "owner") and not instance.owner_id:
            instance.owner = self.request.user
        return super().form_valid(form)

def invalidate_stats(user):
    if user.is_superuser or user.groups.filter(name="manager").exists():
        cache.delete("home_stats:all")
    cache.delete(f"home_stats:user:{user.id}")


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

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_stats(self.request.user)
        return response

class RecipientUpdateView(OwnerQuerysetMixin, UpdateView):
    model = Recipient
    fields = ["email", "full_name", "comment"]
    success_url = reverse_lazy("mailer:recipient_list")


class RecipientDeleteView(OwnerQuerysetMixin, DeleteView):
    model = Recipient
    success_url = reverse_lazy("mailer:recipient_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_stats(self.request.user)
        return response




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

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_stats(self.request.user)
        return response

class BroadcastUpdateView(OwnerQuerysetMixin, UpdateView):
    model = Broadcast
    fields = ["start_time", "end_time", "message", "recipients"]
    success_url = reverse_lazy("mailer:broadcast_list")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["start_time"].input_formats = ["%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M"]
        form.fields["end_time"].input_formats = ["%d.%m.%Y %H:%M", "%Y-%m-%d %H:%M"]
        return form

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_stats(self.request.user)
        return response

class BroadcastDeleteView(OwnerQuerysetMixin, DeleteView):
    model = Broadcast
    success_url = reverse_lazy("mailer:broadcast_list")

    def form_valid(self, form):
        response = super().form_valid(form)
        invalidate_stats(self.request.user)
        return response





class HomeView(LoginRequiredMixin, TemplateView):
    template_name = "mailer/home_page.html"
    CACHE_TTL = 60 * 15

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        u = self.request.user

        is_manager = u.is_superuser or u.groups.filter(name="manager").exists()
        scope = "all" if is_manager else f"user:{u.id}"
        key = f"home_stats:{scope}"

        stats = cache.get(key)
        if stats is None:
            now = timezone.now()
            if is_manager:
                broadcasts = Broadcast.objects.all()
                recipients = Recipient.objects.all()
            else:
                broadcasts = Broadcast.objects.filter(owner=u)
                recipients = Recipient.objects.filter(owner=u)

            stats = {
                "total_broadcasts": broadcasts.count(),
                "active_broadcasts": broadcasts.filter(
                    start_time__lte=now, end_time__gte=now
                ).count(),
                "total_recipients": recipients.count(),
            }
            cache.set(key, stats, self.CACHE_TTL)

        context.update(stats)
        return context



class BroadcastSendView(LoginRequiredMixin, View):
    def post(self, request, pk):
        broadcast = get_object_or_404(Broadcast, pk=pk)
        u = request.user

        if not (u.is_superuser or u.groups.filter(name='manager').exists() or broadcast.owner_id == u.id):
            messages.error(request, "Нет прав на отправку этой рассылки.")
            return redirect("mailer:broadcast_list")

        result = send_broadcast(broadcast)
        invalidate_stats(request.user)
        if result["error"]:
            messages.error(request, result["error"])
        else:
            messages.success(
                request,
                f"Рассылка отправлена. Успешно: {result['sent']}, ошибок: {result['failed']}."
            )

        return redirect("mailer:broadcast_list")