from django.db import models
from django.contrib.auth.models import User


# Stores information about each movie in the database.
class Movie(models.Model):

    # Stores the movie's title.
    title = models.CharField(max_length=200)

    # Stores the movie's genre.
    genre = models.CharField(max_length=50)

    # Stores the year the movie was released.
    release_year = models.PositiveIntegerField()

    # Stores how many copies are available to rent.
    stock = models.PositiveIntegerField(default=5)

    # Stores the rental price of the movie.
    price = models.DecimalField(max_digits=5, decimal_places=2)

    # Stores the URL of the movie's poster.
    poster_url = models.URLField(blank=True)

    # Displays the movie's title and release year.
    def __str__(self):
        return f"{self.title} ({self.release_year})"

    # Checks whether the movie is available to rent.
    @property
    def is_available(self):
        return self.stock > 0


# Stores information about movies rented by users.
class Rental(models.Model):

    # Connects each rental to the user who rented the movie.
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='rentals'
    )

    # Connects each rental to the movie being rented.
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='rentals'
    )

    # Automatically records when the movie was rented.
    rented_at = models.DateTimeField(auto_now_add=True)

    # Records when the movie is returned.
    # Allows this field to remain empty while the movie is rented.
    returned_at = models.DateTimeField(null=True, blank=True)

    # Records the price paid for the rental.
    rental_price = models.DecimalField(max_digits=5, decimal_places=2)

    # Displays the newest rentals first.
    class Meta:
        ordering = ['-rented_at']

    # Displays the username and movie title for each rental.
    def __str__(self):
        return f"{self.user.username} → {self.movie.title}"

    # Checks whether the movie has not been returned yet.
    @property
    def is_active(self):
        return self.returned_at is None


# Stores additional information about registered users.
class UserProfile(models.Model):

    # Connects one profile to one Django user account.
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name='profile'
    )

    # Stores the user's phone number.
    phone_number = models.CharField(max_length=15, blank=True)

    # Automatically records when the profile was created.
    date_created = models.DateTimeField(auto_now_add=True)

    # Returns the username when displaying the profile.
    def __str__(self):
        return self.user.username

    # Allows the username to be accessed through the profile.
    @property
    def username(self):
        return self.user.username