import  secrets
from django.contrib.auth.models import Group
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.views.generic import CreateView

from config.settings import EMAIL_HOST_USER
from users.forms import UserRegisterForm
from users.models import User


class UserCreateView(CreateView):
    model = User
    form_class = UserRegisterForm
    success_url = reverse_lazy("users:login")

    def form_valid(self, form):
        user = form.save(commit=False)
        user.is_active = False
        token = secrets.token_hex(16)
        user.token = token
        user.save()


        user_group, _ = Group.objects.get_or_create(name='user')
        user.groups.add(user_group)

        host = self.request.get_host()
        url = f"http://{host}/users/email-confirm/{token}/"
        send_mail(
            subject = "Подтверждение почты",
            message = f"Перейди по ссылки, для подтверждения почты {url}",
            from_email = EMAIL_HOST_USER,
            recipient_list = [user.email],
        )
        self.object = user
        return redirect(self.get_success_url())


def email_verification(request, token):
    user =get_object_or_404(User, token=token)
    user.is_active = True
    user.save()
    return redirect(reverse("users:login"))
