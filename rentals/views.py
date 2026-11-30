
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.utils import timezone

from .models import Movie, Rental


def movie_list(request):
    genre = request.GET.get('genre', '')
    search_query = request.GET.get('search', '')

    movies = Movie.objects.all().order_by('title')

    if genre:
        movies = movies.filter(genre=genre)

    if search_query:
        movies = movies.filter(title__icontains=search_query)

    genres = Movie.objects.values_list(
        'genre', flat=True
    ).distinct()

    return render(request, 'rentals/movie_list.html', {
        'movies': movies,
        'genres': genres,
        'selected_genre': genre,
        'search_query': search_query
    })


def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    return render(request, 'rentals/movie_detail.html', {
        'movie': movie
    })


@login_required
def rent_movie(request, pk):
    movie = get_object_or_404(Movie, pk=pk)

    if movie.stock <= 0:
        return redirect('movie_detail', pk=pk)

    Rental.objects.create(
        user=request.user,
        movie=movie,
        rental_price=movie.price
    )

    movie.stock -= 1
    movie.save()

    return redirect('my_rentals')


@login_required
def my_rentals(request):
    active = Rental.objects.filter(
        user=request.user,
        returned_at__isnull=True
    )

    history = Rental.objects.filter(
        user=request.user,
        returned_at__isnull=False
    )

    return render(request, 'rentals/my_rentals.html', {
        'active_rentals': active,
        'rental_history': history
    })


@login_required
def return_movie(request, rental_id):
    rental = get_object_or_404(
        Rental,
        id=rental_id,
        user=request.user
    )

    if rental.returned_at is None:
        rental.returned_at = timezone.now()
        rental.save()

        rental.movie.stock += 1
        rental.movie.save()

    return redirect('my_rentals')


def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('movie_list')
    else:
        form = UserCreationForm()

    return render(request, 'rentals/register.html', {
        'form': form
    })
