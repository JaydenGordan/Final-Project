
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

    # Finds the movie using its database ID or displays a 404 error.
    movie = get_object_or_404(Movie, pk=pk)

    # Sends the selected movie information to its detail webpage.
    return render(request, 'rentals/movie_detail.html', {
        'movie': movie
    })


# Allows logged-in users to rent a movie.
@login_required
def rent_movie(request, pk):

    # Finds the movie the user wants to rent.
    movie = get_object_or_404(Movie, pk=pk)

    # Checks whether any copies of the movie are available.
    if movie.stock <= 0:

        # Returns the user to the movie page if no copies are available.
        return redirect('movie_detail', pk=pk)

    # Creates a rental record connected to the logged-in user and movie.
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


# Handles the creation of new user accounts.
def register(request):

    # Checks whether the user submitted the registration form.
    if request.method == 'POST':

        # Collects the username and password entered into the form.
        form = UserCreationForm(request.POST)

        # Checks that the registration information is valid.
        if form.is_valid():

            # Creates and saves the new Django user account.
            user = form.save()

            # Creates an additional profile connected to the new user.
            UserProfile.objects.create(user=user)

            # Automatically logs the new user into the website.
            login(request, user)

            # Redirects the newly registered user to the movie catalog.
            return redirect('movie_list')

    else:
        # Creates an empty registration form for a new visitor.
        form = UserCreationForm()

    # Displays the registration page and passes it the form.
    return render(request, 'rentals/register.html', {
        'form': form
    })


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
