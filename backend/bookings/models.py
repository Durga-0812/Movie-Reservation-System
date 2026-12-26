from django.db import models
from django.db.models import Q
from django.contrib.auth.models import User


class Theatre(models.Model):
    name = models.CharField(max_length=200)
    address = models.TextField()
    city = models.CharField(max_length=100)

    def __str__(self):
        return self.name


class Screen(models.Model):
    theatre = models.ForeignKey(
        Theatre,
        on_delete=models.CASCADE,
        related_name='screens'
    )
    screen_number = models.CharField(max_length=20)

    class Meta:
        unique_together = ('theatre', 'screen_number')

    def __str__(self):
        return f"{self.theatre.name} - {self.screen_number}"


class Movie(models.Model):
    name = models.CharField(max_length=200)
    description = models.TextField()
    language = models.CharField(max_length=50)
    duration = models.IntegerField()

    # Movie poster image
    poster = models.ImageField(
        upload_to='movie_posters/',
        null=True,
        blank=True
    )

    # Retained for compatibility with existing data
    theatre = models.ForeignKey(
        Theatre,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='movies'
    )

    screen_number = models.CharField(
        max_length=20,
        default='Screen 1'
    )

    start_time = models.DateTimeField()
    ticket_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=150
    )

    def __str__(self):
        return self.name


class MovieShow(models.Model):
    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='shows'
    )

    theatre = models.ForeignKey(
        Theatre,
        on_delete=models.CASCADE,
        related_name='shows'
    )

    screen = models.ForeignKey(
        Screen,
        on_delete=models.CASCADE,
        related_name='shows'
    )

    start_time = models.DateTimeField()

    ticket_price = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        default=150
    )

    def __str__(self):
        return f"{self.movie.name} - {self.theatre.name} - {self.start_time}"


class Seat(models.Model):

    STATUS_CHOICES = [
        ('AVAILABLE', 'Available'),
        ('BOOKED', 'Booked'),
    ]

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='seats'
    )

    show = models.ForeignKey(
        MovieShow,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='seats'
    )

    seat_number = models.CharField(max_length=10)

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='AVAILABLE'
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['movie', 'seat_number'],
                condition=Q(show__isnull=True),
                name='unique_legacy_movie_seat'
            ),
            models.UniqueConstraint(
                fields=['show', 'seat_number'],
                condition=Q(show__isnull=False),
                name='unique_seat_per_show'
            )
        ]

    def __str__(self):
        return f"{self.movie.name} - {self.seat_number}"


class Booking(models.Model):

    STATUS_CHOICES = [
        ('CONFIRMED', 'Confirmed'),
        ('CANCELLED', 'Cancelled'),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    movie = models.ForeignKey(
        Movie,
        on_delete=models.CASCADE,
        related_name='bookings'
    )

    show = models.ForeignKey(
        MovieShow,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bookings'
    )

    booking_date = models.DateTimeField(auto_now_add=True)

    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='CONFIRMED'
    )

    idempotency_key = models.UUIDField(
        unique=True,
        null=True,
        blank=True
    )

    def __str__(self):
        return f"Booking {self.id}"


class BookingSeat(models.Model):

    booking = models.ForeignKey(
        Booking,
        on_delete=models.CASCADE,
        related_name='booking_seats'
    )

    seat = models.ForeignKey(
        Seat,
        on_delete=models.CASCADE,
        related_name='booking_history'
    )

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['booking', 'seat'],
                name='unique_seat_in_booking'
            )
        ]

    def __str__(self):
        return f"{self.booking.id} - {self.seat.seat_number}"