from rest_framework import serializers
from .models import (
    Theatre, Screen, Movie, MovieShow,
    Seat, Booking, BookingSeat
)


class TheatreSerializer(serializers.ModelSerializer):
    class Meta:
        model = Theatre
        fields = '__all__'


class ScreenSerializer(serializers.ModelSerializer):
    theatre_name = serializers.CharField(
        source='theatre.name',
        read_only=True
    )

    class Meta:
        model = Screen
        fields = ['id', 'theatre', 'theatre_name', 'screen_number']


class MovieShowSerializer(serializers.ModelSerializer):

    movie_name = serializers.CharField(
        source='movie.name',
        read_only=True
    )

    movie_poster = serializers.ImageField(
        source='movie.poster',
        read_only=True
    )

    theatre_details = TheatreSerializer(
        source='theatre',
        read_only=True
    )

    screen_details = ScreenSerializer(
        source='screen',
        read_only=True
    )

    class Meta:
        model = MovieShow
        fields = [
            'id',
            'movie',
            'movie_name',
            'movie_poster',
            'theatre',
            'theatre_details',
            'screen',
            'screen_details',
            'start_time',
            'ticket_price'
        ]


class MovieSerializer(serializers.ModelSerializer):

    theatre_details = TheatreSerializer(
        source='theatre',
        read_only=True
    )

    shows = MovieShowSerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Movie
        fields = '__all__'


class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = '__all__'


class BookingSeatSerializer(serializers.ModelSerializer):

    seat_number = serializers.CharField(
        source='seat.seat_number',
        read_only=True
    )

    class Meta:
        model = BookingSeat
        fields = ['id', 'seat_number', 'price']


class BookingSerializer(serializers.ModelSerializer):

    booking_seats = BookingSeatSerializer(
        many=True,
        read_only=True
    )

    movie_name = serializers.CharField(
        source='movie.name',
        read_only=True
    )

    username = serializers.CharField(
        source='user.username',
        read_only=True
    )

    theatre_name = serializers.SerializerMethodField()
    theatre_address = serializers.SerializerMethodField()
    theatre_city = serializers.SerializerMethodField()
    screen_number = serializers.SerializerMethodField()
    show_time = serializers.SerializerMethodField()

    class Meta:
        model = Booking
        fields = [
            'id',
            'username',
            'movie',
            'movie_name',
            'show',
            'booking_date',
            'total_amount',
            'status',
            'booking_seats',
            'theatre_name',
            'theatre_address',
            'theatre_city',
            'screen_number',
            'show_time'
        ]

    def get_theatre_name(self, obj):
        if obj.show:
            return obj.show.theatre.name
        if obj.movie.theatre:
            return obj.movie.theatre.name
        return None

    def get_theatre_address(self, obj):
        if obj.show:
            return obj.show.theatre.address
        if obj.movie.theatre:
            return obj.movie.theatre.address
        return None

    def get_theatre_city(self, obj):
        if obj.show:
            return obj.show.theatre.city
        if obj.movie.theatre:
            return obj.movie.theatre.city
        return None

    def get_screen_number(self, obj):
        if obj.show:
            return obj.show.screen.screen_number
        if obj.movie.screen_number:
            return obj.movie.screen_number
        return None

    def get_show_time(self, obj):
        if obj.show:
            return obj.show.start_time
        if obj.movie.start_time:
            return obj.movie.start_time
        return None