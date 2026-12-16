from django.urls import include, path
from django.views.decorators.cache import cache_page

from mailer.apps import MailerConfig
from mailer.views import (RecipientListView, RecipientCreateView, RecipientUpdateView, RecipientDeleteView,
                          MessageListView, MessageCreateView, MessageUpdateView, MessageDeleteView,
                          BroadcastListView, BroadcastCreateView, BroadcastUpdateView, BroadcastDeleteView, HomeView,
                          BroadcastSendView,
                          )


app_name = MailerConfig.name


urlpatterns = [
    path("", HomeView.as_view(), name="home"),

    path("recipients/", RecipientListView.as_view(), name="recipient_list"),
    path("recipients/create/", RecipientCreateView.as_view(), name="recipient_create"),
    path("recipients/<int:pk>/update/", RecipientUpdateView.as_view(), name="recipient_update"),
    path("recipients/<int:pk>/delete/", RecipientDeleteView.as_view(), name="recipient_delete"),

    path("messages/", MessageListView.as_view(), name="message_list"),
    path("messages/create/", MessageCreateView.as_view(), name="message_create"),
    path("messages/<int:pk>/update/", MessageUpdateView.as_view(), name="message_update"),
    path("messages/<int:pk>/delete/", MessageDeleteView.as_view(), name="message_delete"),

    path("broadcasts/", BroadcastListView.as_view(), name="broadcast_list"),
    path("broadcasts/create/", BroadcastCreateView.as_view(), name="broadcast_create"),
    path("broadcasts/<int:pk>/update/", BroadcastUpdateView.as_view(), name="broadcast_update"),
    path("broadcasts/<int:pk>/delete/", BroadcastDeleteView.as_view(), name="broadcast_delete"),

    path("broadcasts/<int:pk>/send/", BroadcastSendView.as_view(), name="broadcast_send"),

]

