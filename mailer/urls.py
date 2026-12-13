from django.urls import include, path
from django.views.decorators.cache import cache_page

from mailer.apps import MailerConfig
from mailer.views import (RecipientListView, RecipientCreateView,
                           RecipientUpdateView, RecipientDeleteView, )

app_name = MailerConfig.name


urlpatterns = [
    path("recipients/", RecipientListView.as_view(), name="recipient_list"),
    path("recipients/create/", RecipientCreateView.as_view(), name="recipient_create"),
    path("recipients/<int:pk>/update/", RecipientUpdateView.as_view(), name="recipient_update"),
    path("recipients/<int:pk>/delete/", RecipientDeleteView.as_view(), name="recipient_delete"),
]

