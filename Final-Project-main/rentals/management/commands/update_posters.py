import csv
from django.conf import settings
from django.core.management.base import BaseCommand
from rentals.models import Movie


class Command(BaseCommand):
    help = 'Update movie poster URLs from CSV'

    def handle(self, *args, **kwargs):
        csv_file = settings.BASE_DIR / 'movie_posters.csv'

        with open(csv_file, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)

            for row in reader:
                Movie.objects.filter(title=row['title']).update(
                    poster_url=row['poster_url']
                )

        self.stdout.write(
            self.style.SUCCESS('Movie posters updated successfully!')
        )