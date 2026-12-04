from django.urls import path

from . import views

app_name = 'properties'

urlpatterns = [
    path('', views.PropertyListView.as_view(), name='list'),
    path('properties/mine/', views.MyPropertiesView.as_view(), name='mine'),
    path('properties/create/', views.property_create, name='create'),
    path('properties/<int:pk>/', views.PropertyDetailView.as_view(), name='detail'),
    path('properties/<int:pk>/edit/', views.PropertyUpdateView.as_view(), name='edit'),
    path('properties/<int:pk>/delete/', views.PropertyDeleteView.as_view(), name='delete'),
    path('properties/<int:pk>/request/', views.deal_request_create, name='request'),
]