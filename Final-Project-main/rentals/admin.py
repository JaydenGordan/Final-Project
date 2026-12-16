from django.contrib import admin
from django.db.models import Count
from .models import Movie, Rental

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):

    # Choose which columns appear in the movie list.
    list_display = ('title', 'genre', 'release_year', 'stock', 'times_rented')

    # Count every rental associated with each movie.
    def get_queryset(self, request):
        queryset = super().get_queryset(request)

        return queryset.annotate(
            rental_count=Count('rentals')
        )

    # Display the total rental count.
    @admin.display(description='Times Rented', ordering='rental_count')
    def times_rented(self, obj):
        return obj.rental_count

@admin.register(Rental)
class RentalAdmin(admin.ModelAdmin):
    list_display = ('user', 'movie', 'rented_at', 'returned_at', 'rental_price')
    list_filter = ('returned_at',)