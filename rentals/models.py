from django.db import models
from django.contrib.auth.models import User

class Movie(models.Model):
    title = models.CharField(max_length=200)
    genre = models.CharField(max_length=50)
    release_year = models.PositiveIntegerField()
    stock = models.PositiveIntegerField(default=5)
    price = models.DecimalField(max_digits=5, decimal_places=2)
    poster_url = models.URLField(blank=True)

    def __str__(self):
        return f"{self.title} ({self.release_year})"

    @property
    def is_available(self):
        return self.stock > 0

class Rental(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='rentals')
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='rentals')
    rented_at = models.DateTimeField(auto_now_add=True)
    returned_at = models.DateTimeField(null=True, blank=True)
    rental_price = models.DecimalField(max_digits=5, decimal_places=2)

    class Meta:
        ordering = ['-rented_at']

    def __str__(self):
        return f"{self.user.username} → {self.movie.title}"

    @property
    def is_active(self):
        return self.returned_at is None