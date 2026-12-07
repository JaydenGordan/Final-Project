import csv
from django.core.management.base import BaseCommand
from rentals.models import Movie
from django.conf import settings

class Command(BaseCommand):
    help = 'Import movies from a CSV file'

    def handle(self, *args, **kwargs):
        self.stdout.write('Starting movie import...')

        csv_file = settings.BASE_DIR / 'movies.csv'

        with open(csv_file, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)

            for row in reader:
                Movie.objects.get_or_create(
                    title=row['title'],
                    defaults={
                        'genre': row['genre'],
                        'release_year': int(row['release_year']),
                        'stock': int(row['stock']),
                        'price': row['price']
                    }
                )
        self.stdout.write(
            self.style.SUCCESS('Movies imported successfully!')
        )
