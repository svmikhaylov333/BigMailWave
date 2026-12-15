
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path("", RedirectView.as_view(url="/recipients/", permanent=False)),
    path("", include("mailer.urls", namespace="mailer")),
    # path("users/", include("users.urls", namespace="users")),
]
