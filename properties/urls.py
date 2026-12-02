from django.urls import path

from . import views

app_name = 'properties'

urlpatterns = [
    path('', views.property_list, name='list'),
    path('properties/mine/', views.my_properties, name='mine'),
    path('properties/create/', views.property_create, name='create'),
    path('properties/<int:pk>/', views.property_detail, name='detail'),
    path('properties/<int:pk>/edit/', views.property_edit, name='edit'),
    path('properties/<int:pk>/delete/', views.property_delete, name='delete'),
    path('properties/<int:pk>/request/', views.deal_request_create, name='request'),
]