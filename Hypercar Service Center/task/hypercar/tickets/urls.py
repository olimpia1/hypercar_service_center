from django.urls import path
from .views import welcome
from tickets.views import WelcomeView

urlpatterns = [
    path('welcome', welcome),
]
