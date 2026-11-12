from django.urls import path

from . import views

app_name = 'contacto'

urlpatterns = [
    path('contacto/', views.ContactView.as_view(), name='index'),
    path('buzon/login/', views.BuzonLoginView.as_view(), name='buzon_login'),
    path('buzon/logout/', views.BuzonLogoutView.as_view(), name='buzon_logout'),
    path('buzon/', views.BuzonInboxView.as_view(), name='buzon'),
    path('buzon/mensaje/<int:pk>/', views.BuzonMessageDetailView.as_view(), name='buzon_detail'),
    path('buzon/mensaje/<int:pk>/accion/', views.BuzonMessageActionView.as_view(), name='buzon_action'),
]
