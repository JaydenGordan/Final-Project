from django.urls import path
from . import views

urlpatterns = [
    path('', views.movie_list, name='movie_list'),
    path('movie/<int:pk>/', views.movie_detail, name='movie_detail'),
    path('rent/<int:pk>/', views.rent_movie, name='rent_movie'),
    path('my-rentals/', views.my_rentals, name='my_rentals'),
    path('return/<int:rental_id>/', views.return_movie, name='return_movie'),
    path('register/', views.register, name='register'),
]