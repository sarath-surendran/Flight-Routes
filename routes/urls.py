from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),

    path('add-route/', views.add_route, name='add_route'),
    path('edit-route/<int:pk>/', views.edit_route, name='edit_route'),
    path('delete-route/<int:pk>/', views.delete_route, name='delete_route'),

    path('search-node/', views.search_node, name='search_node'),
    path('longest-route/', views.longest_route, name='longest_route'),
    path('shortest-path/', views.shortest_path, name='shortest_path'),
]

