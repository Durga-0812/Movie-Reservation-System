from django.contrib import admin
from .models import Theatre, Screen, Movie, MovieShow, Seat, Booking, BookingSeat


@admin.register(Theatre)
class TheatreAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'city', 'address')
    search_fields = ('name', 'city')


@admin.register(Screen)
class ScreenAdmin(admin.ModelAdmin):
    list_display = ('id', 'screen_number', 'theatre')
    list_filter = ('theatre',)
    search_fields = ('screen_number', 'theatre__name')


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'name',
        'language',
        'duration',
        'theatre',
        'screen_number',
        'start_time',
        'ticket_price'
    )
    list_filter = ('language', 'theatre')
    search_fields = ('name', 'language', 'theatre__name')


@admin.register(MovieShow)
class MovieShowAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'movie',
        'theatre',
        'screen',
        'start_time',
        'ticket_price'
    )
    list_filter = ('theatre', 'screen', 'movie')
    search_fields = ('movie__name', 'theatre__name')


@admin.register(Seat)
class SeatAdmin(admin.ModelAdmin):
    list_display = ('id', 'movie', 'show', 'seat_number', 'status')
    list_filter = ('movie', 'show', 'status')


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'user',
        'movie',
        'show',
        'total_amount',
        'status',
        'booking_date'
    )
    list_filter = ('status', 'movie')


@admin.register(BookingSeat)
class BookingSeatAdmin(admin.ModelAdmin):
    list_display = ('id', 'booking', 'seat', 'price')