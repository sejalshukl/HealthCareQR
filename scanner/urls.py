from django.urls import path
from scanner.views import generateqr, scanner

urlpatterns = [
    path('generateqr', generateqr, name='generateqr'),
    path('scanner',scanner,name='scanner')
]