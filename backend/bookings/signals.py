from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Movie, Seat


@receiver(post_save, sender=Movie)
def create_movie_seats(sender, instance, created, **kwargs):

    if created:

        seat_numbers = [
            f"{row}{number}"
            for row in ['A', 'B', 'C', 'D']
            for number in range(1, 6)
        ]

        Seat.objects.bulk_create([
            Seat(
                movie=instance,
                seat_number=seat_number
            )
            for seat_number in seat_numbers
        ])