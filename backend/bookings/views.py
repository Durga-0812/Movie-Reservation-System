from rest_framework.decorators import (
    api_view,
    permission_classes,
    authentication_classes
)
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.authentication import TokenAuthentication

from django.db import transaction
from django.utils import timezone
from django.contrib.auth.models import User
from django.contrib.auth import authenticate

from rest_framework.authtoken.models import Token

from decimal import Decimal

from .models import (
    Movie, Theatre, Screen, MovieShow,
    Seat, Booking, BookingSeat
)

from .serializers import (
    MovieSerializer,
    TheatreSerializer,
    ScreenSerializer,
    MovieShowSerializer,
    SeatSerializer,
    BookingSerializer
)


# ==========================================
# MOVIE APIs
# ==========================================

# GET ALL MOVIES

@api_view(['GET'])
def get_movies(request):

    movies = Movie.objects.all().order_by('id')

    serializer = MovieSerializer(
        movies,
        many=True,
        context={'request': request}
    )

    return Response(serializer.data, status=status.HTTP_200_OK)


# GET SHOWS FOR A PARTICULAR MOVIE

@api_view(['GET'])
def get_movie_shows(request, movie_id):

    try:
        movie = Movie.objects.get(id=movie_id)

    except Movie.DoesNotExist:
        return Response(
            {"error": "Movie not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    shows = MovieShow.objects.filter(
        movie=movie,
        start_time__gt=timezone.now()
    ).select_related(
        'movie', 'theatre', 'screen'
    ).order_by('start_time')

    serializer = MovieShowSerializer(
        shows,
        many=True,
        context={'request': request}
    )

    return Response({
        "movie": movie.name,
        "poster": request.build_absolute_uri(movie.poster.url)
        if movie.poster else None,
        "shows": serializer.data
    }, status=status.HTTP_200_OK)


# ==========================================
# THEATRE AND SCREEN APIs
# ==========================================

# GET ALL THEATRES

@api_view(['GET'])
def get_theatres(request):

    theatres = Theatre.objects.all().order_by('name')

    serializer = TheatreSerializer(theatres, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


# GET SCREENS FOR A THEATRE

@api_view(['GET'])
def get_theatre_screens(request, theatre_id):

    try:
        theatre = Theatre.objects.get(id=theatre_id)

    except Theatre.DoesNotExist:
        return Response(
            {"error": "Theatre not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    screens = Screen.objects.filter(
        theatre=theatre
    ).order_by('screen_number')

    serializer = ScreenSerializer(screens, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


# ==========================================
# SEAT APIs
# ==========================================

# GET AVAILABLE SEATS FOR AN OLD MOVIE BOOKING

@api_view(['GET'])
def get_available_seats(request, movie_id):

    try:
        movie = Movie.objects.get(id=movie_id)

    except Movie.DoesNotExist:
        return Response(
            {"error": "Movie not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    seats = Seat.objects.filter(
        movie=movie,
        show__isnull=True,
        status='AVAILABLE'
    ).order_by('seat_number')

    serializer = SeatSerializer(seats, many=True)

    return Response({
        "movie": movie.name,
        "available_seats": serializer.data
    }, status=status.HTTP_200_OK)


# GET AVAILABLE SEATS FOR A PARTICULAR SHOW

@api_view(['GET'])
def get_show_seats(request, show_id):

    try:
        show = MovieShow.objects.select_related(
            'movie', 'theatre', 'screen'
        ).get(id=show_id)

    except MovieShow.DoesNotExist:
        return Response(
            {"error": "Show not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    seats = Seat.objects.filter(
        show=show,
        status='AVAILABLE'
    ).order_by('seat_number')

    serializer = SeatSerializer(seats, many=True)

    return Response({
        "show_id": show.id,
        "movie": show.movie.name,
        "theatre": show.theatre.name,
        "screen": show.screen.screen_number,
        "show_time": show.start_time,
        "ticket_price": show.ticket_price,
        "available_seats": serializer.data
    }, status=status.HTTP_200_OK)


# ==========================================
# CREATE BOOKING
# ==========================================

@api_view(['POST'])
def create_booking(request):

    movie_id = request.data.get('movie_id')
    show_id = request.data.get('show_id')
    user_id = request.data.get('user_id')
    seat_numbers = request.data.get('seat_numbers')
    idempotency_key = request.data.get('idempotency_key')

    if not movie_id or not user_id or not seat_numbers:
        return Response(
            {"error": "movie_id, user_id and seat_numbers are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if not isinstance(seat_numbers, list) or not seat_numbers:
        return Response(
            {"error": "Select valid seats"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if len(seat_numbers) != len(set(seat_numbers)):
        return Response(
            {"error": "Duplicate seat numbers are not allowed"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if len(seat_numbers) > 6:
        return Response(
            {"error": "Maximum 6 seats can be booked"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if idempotency_key:

        existing_booking = Booking.objects.filter(
            idempotency_key=idempotency_key
        ).first()

        if existing_booking:
            return Response(
                BookingSerializer(existing_booking).data,
                status=status.HTTP_200_OK
            )

    try:

        with transaction.atomic():

            movie = Movie.objects.get(id=movie_id)
            user = User.objects.get(id=user_id)

            show = None

            if show_id:

                show = MovieShow.objects.select_for_update().select_related(
                    'movie', 'theatre', 'screen'
                ).get(
                    id=show_id,
                    movie=movie
                )

                if show.start_time <= timezone.now():
                    return Response(
                        {"error": "Show booking time has expired"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                seats = list(
                    Seat.objects.select_for_update()
                    .filter(
                        movie=movie,
                        show=show,
                        seat_number__in=seat_numbers
                    )
                    .order_by('id')
                )

                price_per_seat = show.ticket_price

            else:

                if movie.start_time <= timezone.now():
                    return Response(
                        {"error": "Movie booking time has expired"},
                        status=status.HTTP_400_BAD_REQUEST
                    )

                seats = list(
                    Seat.objects.select_for_update()
                    .filter(
                        movie=movie,
                        show__isnull=True,
                        seat_number__in=seat_numbers
                    )
                    .order_by('id')
                )

                price_per_seat = movie.ticket_price

            if len(seats) != len(seat_numbers):
                return Response(
                    {"error": "One or more seats are invalid"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            unavailable_seats = [
                seat.seat_number
                for seat in seats
                if seat.status != 'AVAILABLE'
            ]

            if unavailable_seats:
                return Response(
                    {
                        "error": "Some seats are already booked",
                        "unavailable_seats": unavailable_seats
                    },
                    status=status.HTTP_409_CONFLICT
                )

            total_amount = price_per_seat * len(seats)

            if len(seats) >= 4:
                total_amount *= Decimal('0.85')

            total_amount = total_amount.quantize(
                Decimal('0.01')
            )

            booking = Booking.objects.create(
                user=user,
                movie=movie,
                show=show,
                total_amount=total_amount,
                status='CONFIRMED',
                idempotency_key=idempotency_key or None
            )

            for seat in seats:

                BookingSeat.objects.create(
                    booking=booking,
                    seat=seat,
                    price=price_per_seat
                )

                seat.status = 'BOOKED'
                seat.save(update_fields=['status'])

            return Response(
                BookingSerializer(booking).data,
                status=status.HTTP_201_CREATED
            )

    except Movie.DoesNotExist:
        return Response(
            {"error": "Movie not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    except User.DoesNotExist:
        return Response(
            {"error": "User not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    except MovieShow.DoesNotExist:
        return Response(
            {"error": "Selected show does not belong to this movie"},
            status=status.HTTP_404_NOT_FOUND
        )


# ==========================================
# USER BOOKING APIs
# ==========================================

# GET USER BOOKINGS

@api_view(['GET'])
def get_user_bookings(request, user_id):

    try:
        user = User.objects.get(id=user_id)

    except User.DoesNotExist:
        return Response(
            {"error": "User not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    bookings = Booking.objects.filter(
        user=user
    ).order_by('-booking_date')

    serializer = BookingSerializer(bookings, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)


# GET BOOKING BY ID

@api_view(['GET'])
def get_booking_by_id(request, booking_id):

    try:
        booking = Booking.objects.get(id=booking_id)

    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )

    serializer = BookingSerializer(booking)

    return Response(serializer.data, status=status.HTTP_200_OK)


# CANCEL BOOKING

@api_view(['POST'])
def cancel_booking(request, booking_id):

    try:

        with transaction.atomic():

            booking = Booking.objects.select_for_update().get(
                id=booking_id
            )

            if booking.status == 'CANCELLED':
                return Response(
                    {"error": "Booking is already cancelled"},
                    status=status.HTTP_400_BAD_REQUEST
                )

            booking_seats = list(
                BookingSeat.objects.filter(
                    booking=booking
                ).select_related('seat').order_by('seat_id')
            )

            seat_ids = [
                item.seat_id for item in booking_seats
            ]

            seats = Seat.objects.select_for_update().filter(
                id__in=seat_ids
            ).order_by('id')

            for seat in seats:
                seat.status = 'AVAILABLE'
                seat.save(update_fields=['status'])

            booking.status = 'CANCELLED'
            booking.save(update_fields=['status'])

            return Response(
                {
                    "message": "Booking cancelled successfully",
                    "booking_id": booking.id,
                    "status": booking.status
                },
                status=status.HTTP_200_OK
            )

    except Booking.DoesNotExist:
        return Response(
            {"error": "Booking not found"},
            status=status.HTTP_404_NOT_FOUND
        )


# ==========================================
# USER REGISTRATION
# ==========================================

@api_view(['POST'])
@permission_classes([AllowAny])
def register_user(request):

    username = request.data.get('username')
    password = request.data.get('password')
    email = request.data.get('email', '')

    if not username or not password:
        return Response(
            {"error": "Username and password are required"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if len(password) < 8:
        return Response(
            {"error": "Password must contain at least 8 characters"},
            status=status.HTTP_400_BAD_REQUEST
        )

    if User.objects.filter(username=username).exists():
        return Response(
            {"error": "Username already exists"},
            status=status.HTTP_400_BAD_REQUEST
        )

    user = User.objects.create_user(
        username=username,
        password=password,
        email=email
    )

    token, created = Token.objects.get_or_create(user=user)

    return Response({
        "message": "Registration successful",
        "user_id": user.id,
        "username": user.username,
        "token": token.key
    }, status=status.HTTP_201_CREATED)


# ==========================================
# USER LOGIN
# ==========================================

@api_view(['POST'])
@permission_classes([AllowAny])
def login_user(request):

    username = request.data.get('username')
    password = request.data.get('password')

    user = authenticate(
        username=username,
        password=password
    )

    if user is None:
        return Response(
            {"error": "Invalid username or password"},
            status=status.HTTP_401_UNAUTHORIZED
        )

    token, created = Token.objects.get_or_create(user=user)

    return Response({
        "message": "Login successful",
        "user_id": user.id,
        "username": user.username,
        "token": token.key,
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser
    }, status=status.HTTP_200_OK)


# ==========================================
# ADMIN DASHBOARD APIs
# ==========================================

# ADMIN DASHBOARD STATISTICS

@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAdminUser])
def admin_dashboard(request):

    total_users = User.objects.filter(is_staff=False).count()

    total_bookings = Booking.objects.count()

    confirmed_bookings = Booking.objects.filter(
        status='CONFIRMED'
    ).count()

    cancelled_bookings = Booking.objects.filter(
        status='CANCELLED'
    ).count()

    total_revenue = sum(
        booking.total_amount
        for booking in Booking.objects.filter(status='CONFIRMED')
    )

    return Response({
        "total_users": total_users,
        "total_bookings": total_bookings,
        "confirmed_bookings": confirmed_bookings,
        "cancelled_bookings": cancelled_bookings,
        "total_revenue": total_revenue
    }, status=status.HTTP_200_OK)


# ADMIN VIEW ALL USERS

@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAdminUser])
def admin_users(request):

    users = User.objects.filter(
        is_staff=False
    ).order_by('-date_joined')

    user_data = []

    for user in users:

        user_data.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "date_joined": user.date_joined
        })

    return Response(user_data, status=status.HTTP_200_OK)


# ADMIN VIEW ALL BOOKINGS

@api_view(['GET'])
@authentication_classes([TokenAuthentication])
@permission_classes([IsAdminUser])
def admin_bookings(request):

    bookings = Booking.objects.all().order_by('-booking_date')

    serializer = BookingSerializer(bookings, many=True)

    return Response(serializer.data, status=status.HTTP_200_OK)
