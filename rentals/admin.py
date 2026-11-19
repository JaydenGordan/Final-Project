from django.contrib import admin
from .models import Movie, Rental

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'genre', 'release_year', 'stock', 'price')
    list_filter = ('genre', 'release_year')
    search_fields = ('title',)

@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'rented_at', 'returned_at', 'rental_price')
    list_filter = ('returned_at',)