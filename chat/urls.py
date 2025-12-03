from django.urls import path

from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('api/chat/', views.chat_completion, name='chat-completion'),
]
