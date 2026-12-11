
# Imports functions used to display pages, retrieve database records, and redirect users.
from django.shortcuts import render, get_object_or_404, redirect

# Imports the decorator that prevents users from accessing pages without logging in.
from django.contrib.auth.decorators import login_required

# Imports the function used to log users into their accounts.
from django.contrib.auth import login

# Imports Django's built-in registration form.
from django.contrib.auth.forms import UserCreationForm

# Imports the current date and time functionality.
from django.utils import timezone

# Imports the Movie, Rental, and UserProfile database models.
from .models import Movie, Rental, UserProfile

from .forms import RegistrationForm


# Displays all movies and allows users to search and filter by genre.
def movie_list(request):

    # Gets the selected genre from the website's search parameters.
    genre = request.GET.get('genre', '')

    # Gets the movie title entered into the search bar.
    search_query = request.GET.get('search', '')

    # Retrieves all movies and sorts them alphabetically by title.
    movies = Movie.objects.all().order_by('title')

    # Filters the movie list if a genre was selected.
    if genre:
        movies = movies.filter(genre=genre)

    # Searches for movies whose titles contain the entered text.
    if search_query:
        movies = movies.filter(title__icontains=search_query)

    # Retrieves all unique movie genres for the genre filter.
    genres = Movie.objects.values_list(
        'genre', flat=True
    ).distinct()

    # Sends the movie information and search settings to the movie webpage.
    return render(request, 'rentals/movie_list.html', {
        'movies': movies,
        'genres': genres,
        'selected_genre': genre,
        'search_query': search_query
    })

# Displays the details of one selected movie.
def movie_detail(request, pk):

    # Finds the selected movie using its database ID.
    movie = get_object_or_404(Movie, pk=pk)

    # Creates a variable to track whether the user is renting this movie.
    already_renting = False

    # Checks whether the user is logged into the website.
    if request.user.is_authenticated:

        # Checks whether the user has an active rental for this movie.
        already_renting = Rental.objects.filter(
            user=request.user,
            movie=movie,
            returned_at__isnull=True
        ).exists()

    # Sends the movie information and rental status to the webpage.
    return render(request, 'rentals/movie_detail.html', {
        'movie': movie,
        'already_renting': already_renting
    })

# Allows logged-in users to rent a movie.
@login_required
def rent_movie(request, pk):

    # Finds the movie the user wants to rent.
    movie = get_object_or_404(Movie, pk=pk)

    # Checks whether the user already has this movie rented.
    existing_rental = Rental.objects.filter(
        user=request.user,
        movie=movie,
        returned_at__isnull=True
    ).exists()

    # Prevents the user from renting the same movie twice.
    if existing_rental:
        return redirect('movie_detail', pk=pk)

    # Checks whether any copies of the movie are available.
    if movie.stock <= 0:
        return redirect('movie_detail', pk=pk)

    # Creates a new rental connected to the user and movie.
    Rental.objects.create(
        user=request.user,
        movie=movie,
        rental_price=movie.price
    )

    # Decreases the available movie stock by one.
    movie.stock -= 1

    # Saves the updated movie stock in the database.
    movie.save()

    # Sends the user to their rental page.
    return redirect('my_rentals')

# Displays the logged-in user's active rentals and rental history.
@login_required
def my_rentals(request):

    # Retrieves the user's movies that have not been returned.
    active = Rental.objects.filter(
        user=request.user,
        returned_at__isnull=True
    )

    # Retrieves the user's movies that have already been returned.
    history = Rental.objects.filter(
        user=request.user,
        returned_at__isnull=False
    )

    # Sends the active rentals and rental history to the webpage.
    return render(request, 'rentals/my_rentals.html', {
        'active_rentals': active,
        'rental_history': history
    })


# Allows a logged-in user to return one of their rented movies.
@login_required
def return_movie(request, rental_id):

    # Finds the rental using its ID and checks that it belongs to the user.
    rental = get_object_or_404(
        Rental,
        id=rental_id,
        user=request.user
    )

    # Checks whether the movie has not already been returned.
    if rental.returned_at is None:

        # Records the date and time the movie was returned.
        rental.returned_at = timezone.now()

        # Saves the updated rental information in the database.
        rental.save()

        # Increases the available movie stock by one.
        rental.movie.stock += 1

        # Saves the updated movie stock in the database.
        rental.movie.save()

    # Sends the user back to their rental page.
    return redirect('my_rentals')

def register(request):
    # Check whether the user submitted the registration form.
    if request.method == 'POST':
        form = RegistrationForm(request.POST)

        # Make sure all required information is valid.
        if form.is_valid():
            user = form.save()

            # Log the new user into their account.
            login(request, user)

            return redirect('movie_list')

    else:
        # Display an empty registration form.
        form = RegistrationForm()

    return render(request, 'rentals/register.html', {'form': form})

# Displays account information for the currently logged-in user.
@login_required
def my_account(request):

    # Retrieves the currently logged-in user's information.
    user = request.user

    # Sends the user's account information to the account webpage.
    return render(request, 'rentals/my_account.html', {

        # Provides the user's username.
        'username': user.username,

        # Provides the user's email address.
        'email': user.email,

        # Provides the date the account was created.
        'date_joined': user.date_joined
    })
