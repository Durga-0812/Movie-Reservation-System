import os
import secrets
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone
from django.contrib.auth.hashers import make_password, check_password

from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status


# ==========================================
# IN-MEMORY DATABASE
# ==========================================

users = {}
tokens = {}
bookings = []

next_user_id = 1
next_booking_id = 1


# ==========================================
# MOVIES
# ==========================================

movies = [
    {
        "id": 1,
        "name": "Pushpa 2",
        "description": "The continuation of Pushpa's journey.",
        "language": "Telugu",
        "duration": 200,
        "poster": "https://juksun.com/wp-content/uploads/2023/02/Pushpa-2-The-Rule-Movie-Poster-2-1.jpg",
        "ticket_price": 150
    },
    {
        "id": 2,
        "name": "Salaar",
        "description": "An action-packed cinematic experience.",
        "language": "Telugu",
        "duration": 175,
        "poster": "https://tse1.mm.bing.net/th/id/OIP.2y5dfqwj9pvUUoQbUnEzUAHaKs?r=0&rs=1&pid=ImgDetMain&o=7&rm=3",
        "ticket_price": 150
    },
    {
        "id": 3,
        "name": "Devara",
        "description": "An action drama.",
        "language": "Telugu",
        "duration": 180,
        "poster": "https://static.toiimg.com/photo/msid-113734788/113734788.jpg?31084",
        "ticket_price": 150
    },
    {
        "id": 4,
        "name": "Kalki",
        "description": "A science fiction epic.",
        "language": "Telugu",
        "duration": 180,
        "poster": "https://tse1.mm.bing.net/th/id/OIP.MmANwGtKJ4uEm5ojLkIBGwHaLV?r=0&rs=1&pid=ImgDetMain&o=7&rm=3",
        "ticket_price": 150
    },
    {
        "id": 5,
        "name": "RRR",
        "description": "An epic action drama.",
        "language": "Telugu",
        "duration": 187,
        "poster": "https://tse4.mm.bing.net/th/id/OIP.YW6rRYTLdG6M6J79x7_QUgHaLH?r=0&rs=1&pid=ImgDetMain&o=7&rm=3",
        "ticket_price": 150
    },
    {
        "id": 6,
        "name": "Reality",
        "description": "An entertaining movie experience.",
        "language": "Telugu",
        "duration": 150,
        "poster": "https://tse1.mm.bing.net/th/id/OIF.D1St2a2kHmE49vDnbDsojw?r=0&rs=1&pid=ImgDetMain&o=7&rm=3",
        "ticket_price": 150
    },
    {
        "id": 7,
        "name": "Vrushakarma",
        "description": "An upcoming cinematic experience.",
        "language": "Telugu",
        "duration": 150,
        "poster": "https://tse1.mm.bing.net/th/id/OIP.DJQ_naUQair0LJz2-UbNFgHaJQ?r=0&rs=1&pid=ImgDetMain&o=7&rm=3",
        "ticket_price": 150
    },
    {
        "id": 8,
        "name": "King",
        "description": "An action entertainer.",
        "language": "Telugu",
        "duration": 150,
        "poster": "https://images.indianexpress.com/2026/12/srk-king-film.jpg",
        "ticket_price": 150
    }
]


# ==========================================
# THEATRES
# ==========================================

theatres = [
    {
        "id": 1,
        "name": "PVR INOX",
        "address": "Main Road",
        "city": "Hyderabad"
    },
    {
        "id": 2,
        "name": "AMB Cinemas",
        "address": "Gachibowli",
        "city": "Hyderabad"
    },
    {
        "id": 3,
        "name": "Asian Cinemas",
        "address": "Kukatpally",
        "city": "Hyderabad"
    },
    {
        "id": 4,
        "name": "Cinepolis",
        "address": "Hyderabad",
        "city": "Hyderabad"
    }
]


# ==========================================
# SCREENS
# ==========================================

screens = []

for theatre in theatres:
    screens.append({
        "id": theatre["id"],
        "theatre": theatre["id"],
        "theatre_name": theatre["name"],
        "screen_number": 1
    })


# ==========================================
# SHOWS AND SEATS
# ==========================================

shows = []
seats = []

show_id_counter = 1

for movie in movies:

    for theatre in theatres:

        show = {
            "id": show_id_counter,
            "movie": movie["id"],
            "movie_name": movie["name"],
            "movie_poster": movie["poster"],
            "theatre": theatre["id"],
            "theatre_details": theatre.copy(),
            "screen": theatre["id"],
            "screen_details": {
                "id": theatre["id"],
                "theatre": theatre["id"],
                "screen_number": 1
            },
            "start_time": timezone.now() + timedelta(days=1),
            "ticket_price": 150
        }

        shows.append(show)

        # Create 20 seats for every show

        for row in ["A", "B", "C", "D"]:

            for number in range(1, 6):

                seats.append({
                    "id": len(seats) + 1,
                    "movie": movie["id"],
                    "show": show_id_counter,
                    "seat_number": f"{row}{number}",
                    "status": "AVAILABLE"
                })

        show_id_counter += 1


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_user_from_request(request):

    authorization = request.headers.get("Authorization", "")

    if not authorization.startswith("Token "):
        return None

    token = authorization.replace("Token ", "", 1)

    user_id = tokens.get(token)

    if not user_id:
        return None

    return users.get(user_id)


def get_movie(movie_id):

    return next(
        (movie for movie in movies if movie["id"] == movie_id),
        None
    )


def get_show(show_id):

    return next(
        (show for show in shows if show["id"] == show_id),
        None
    )


def get_theatre(theatre_id):

    return next(
        (theatre for theatre in theatres if theatre["id"] == theatre_id),
        None
    )


def format_booking(booking):

    return {
        "id": booking["id"],
        "username": users.get(
            booking["user_id"], {}
        ).get("username", ""),
        "user": users.get(
            booking["user_id"], {}
        ).get("username", ""),
        "movie": booking["movie_name"],
        "movie_name": booking["movie_name"],
        "show": booking["show_id"],
        "booking_date": booking["booking_date"].isoformat(),
        "total_amount": str(booking["total_amount"]),
        "status": booking["status"],
        "booking_seats": [
            {
                "seat_number": seat
            }
            for seat in booking["seat_numbers"]
        ],
        "seats": ", ".join(booking["seat_numbers"]),
        "theatre_name": booking["theatre_name"],
        "theatre_address": booking["theatre_address"],
        "theatre_city": booking["theatre_city"],
        "screen_number": booking["screen_number"],
        "show_time": booking["show_time"].isoformat()
    }


# ==========================================
# MOVIE APIs
# ==========================================

@api_view(["GET"])
def get_movies(request):

    result = []

    for movie in movies:

        movie_data = movie.copy()

        movie_data["theatre_details"] = None

        movie_data["shows"] = [
            show.copy()
            for show in shows
            if show["movie"] == movie["id"]
        ]

        result.append(movie_data)

    return Response(result)


@api_view(["GET"])
def get_movie_shows(request, movie_id):

    movie = get_movie(movie_id)

    if not movie:
        return Response(
            {"error": "Movie not found"},
            status=404
        )

    movie_shows = [
        show.copy()
        for show in shows
        if show["movie"] == movie_id
        and show["start_time"] > timezone.now()
    ]

    for show in movie_shows:
        show["start_time"] = show["start_time"].isoformat()

    return Response({
        "movie": movie["name"],
        "poster": movie["poster"],
        "shows": movie_shows
    })


# ==========================================
# THEATRE APIs
# ==========================================

@api_view(["GET"])
def get_theatres(request):

    return Response(theatres)


@api_view(["GET"])
def get_theatre_screens(request, theatre_id):

    theatre = get_theatre(theatre_id)

    if not theatre:
        return Response(
            {"error": "Theatre not found"},
            status=404
        )

    result = [
        screen
        for screen in screens
        if screen["theatre"] == theatre_id
    ]

    return Response(result)


# ==========================================
# SEAT APIs
# ==========================================

@api_view(["GET"])
def get_available_seats(request, movie_id):

    movie = get_movie(movie_id)

    if not movie:
        return Response(
            {"error": "Movie not found"},
            status=404
        )

    available = [
        seat.copy()
        for seat in seats
        if seat["movie"] == movie_id
        and seat["show"] is None
        and seat["status"] == "AVAILABLE"
    ]

    return Response({
        "movie": movie["name"],
        "available_seats": available
    })


@api_view(["GET"])
def get_show_seats(request, show_id):

    show = get_show(show_id)

    if not show:
        return Response(
            {"error": "Show not found"},
            status=404
        )

    movie = get_movie(show["movie"])

    theatre = get_theatre(show["theatre"])

    show_seats = [
        seat.copy()
        for seat in seats
        if seat["show"] == show_id
    ]

    return Response({
        "show_id": show_id,
        "movie": movie["name"],
        "theatre": theatre["name"],
        "screen": show["screen_details"]["screen_number"],
        "show_time": show["start_time"].isoformat(),
        "ticket_price": 150,
        "available_seats": show_seats
    })


# ==========================================
# CREATE BOOKING
# ==========================================

@api_view(["POST"])
def create_booking(request):

    global next_booking_id

    user = get_user_from_request(request)

    if not user:
        return Response(
            {"error": "Please login first"},
            status=401
        )

    movie_id = request.data.get("movie_id")
    show_id = request.data.get("show_id")
    seat_numbers = request.data.get("seat_numbers")
    idempotency_key = request.data.get("idempotency_key")

    if not movie_id or not show_id or not seat_numbers:
        return Response(
            {"error": "Movie, show and seats are required"},
            status=400
        )

    if not isinstance(seat_numbers, list) or not seat_numbers:
        return Response(
            {"error": "Select valid seats"},
            status=400
        )

    if len(seat_numbers) > 6:
        return Response(
            {"error": "Maximum 6 seats can be booked"},
            status=400
        )

    if len(seat_numbers) != len(set(seat_numbers)):
        return Response(
            {"error": "Duplicate seats are not allowed"},
            status=400
        )

    for booking in bookings:

        if (
            idempotency_key
            and booking.get("idempotency_key") == idempotency_key
        ):
            return Response(format_booking(booking))

    movie = get_movie(int(movie_id))
    show = get_show(int(show_id))

    if not movie or not show or show["movie"] != int(movie_id):
        return Response(
            {"error": "Invalid movie or show"},
            status=404
        )

    if show["start_time"] <= timezone.now():
        return Response(
            {"error": "Show booking time has expired"},
            status=400
        )

    selected = [
        seat for seat in seats
        if seat["show"] == int(show_id)
        and seat["seat_number"] in seat_numbers
    ]

    if len(selected) != len(seat_numbers):
        return Response(
            {"error": "One or more seats are invalid"},
            status=400
        )

    unavailable = [
        seat["seat_number"]
        for seat in selected
        if seat["status"] != "AVAILABLE"
    ]

    if unavailable:
        return Response(
            {
                "error": "Some seats are already booked",
                "unavailable_seats": unavailable
            },
            status=409
        )

    total = Decimal("150") * len(selected)

    if len(selected) >= 4:
        total *= Decimal("0.85")

    total = total.quantize(Decimal("0.01"))

    theatre = get_theatre(show["theatre"])

    for seat in selected:
        seat["status"] = "BOOKED"

    booking = {
        "id": next_booking_id,
        "user_id": user["id"],
        "movie_name": movie["name"],
        "show_id": show["id"],
        "seat_numbers": seat_numbers,
        "total_amount": total,
        "status": "CONFIRMED",
        "booking_date": timezone.now(),
        "theatre_name": theatre["name"],
        "theatre_address": theatre["address"],
        "theatre_city": theatre["city"],
        "screen_number": show["screen_details"]["screen_number"],
        "show_time": show["start_time"],
        "idempotency_key": idempotency_key
    }

    bookings.append(booking)

    next_booking_id += 1

    return Response(
        format_booking(booking),
        status=201
    )


# ==========================================
# USER BOOKING APIs
# ==========================================

@api_view(["GET"])
def get_user_bookings(request, user_id):

    user = get_user_from_request(request)

    if not user or user["id"] != user_id:
        return Response(
            {"error": "Unauthorized"},
            status=401
        )

    result = [
        format_booking(booking)
        for booking in bookings
        if booking["user_id"] == user_id
    ]

    result.reverse()

    return Response(result)


@api_view(["GET"])
def get_booking_by_id(request, booking_id):

    user = get_user_from_request(request)

    if not user:
        return Response(
            {"error": "Unauthorized"},
            status=401
        )

    booking = next(
        (b for b in bookings if b["id"] == booking_id),
        None
    )

    if not booking:
        return Response(
            {"error": "Booking not found"},
            status=404
        )

    if booking["user_id"] != user["id"] and not user["is_staff"]:
        return Response(
            {"error": "Unauthorized"},
            status=403
        )

    return Response(format_booking(booking))


# ==========================================
# CANCEL BOOKING
# ==========================================

@api_view(["POST"])
def cancel_booking(request, booking_id):

    user = get_user_from_request(request)

    if not user:
        return Response(
            {"error": "Unauthorized"},
            status=401
        )

    booking = next(
        (b for b in bookings if b["id"] == booking_id),
        None
    )

    if not booking:
        return Response(
            {"error": "Booking not found"},
            status=404
        )

    if booking["user_id"] != user["id"] and not user["is_staff"]:
        return Response(
            {"error": "Unauthorized"},
            status=403
        )

    if booking["status"] == "CANCELLED":
        return Response(
            {"error": "Booking is already cancelled"},
            status=400
        )

    for seat in seats:

        if (
            seat["show"] == booking["show_id"]
            and seat["seat_number"] in booking["seat_numbers"]
        ):
            seat["status"] = "AVAILABLE"

    booking["status"] = "CANCELLED"

    return Response({
        "message": "Booking cancelled successfully",
        "booking_id": booking_id,
        "status": "CANCELLED"
    })


# ==========================================
# USER REGISTRATION
# ==========================================

@api_view(["POST"])
def register_user(request):

    global next_user_id

    username = request.data.get("username")
    password = request.data.get("password")
    email = request.data.get("email", "")

    if not username or not password:
        return Response(
            {"error": "Username and password are required"},
            status=400
        )

    if len(password) < 8:
        return Response(
            {"error": "Password must contain at least 8 characters"},
            status=400
        )

    if any(
        user["username"] == username
        for user in users.values()
    ):
        return Response(
            {"error": "Username already exists"},
            status=400
        )

    user_id = next_user_id
    next_user_id += 1

    user = {
        "id": user_id,
        "username": username,
        "email": email,
        "password": make_password(password),
        "is_staff": False,
        "is_superuser": False,
        "date_joined": timezone.now().isoformat()
    }

    users[user_id] = user

    token = secrets.token_urlsafe(32)

    tokens[token] = user_id

    return Response({
        "message": "Registration successful",
        "user_id": user_id,
        "username": username,
        "token": token
    }, status=201)


# ==========================================
# USER LOGIN
# ==========================================

@api_view(["POST"])
def login_user(request):

    username = request.data.get("username")
    password = request.data.get("password")

    user = next(
        (
            u for u in users.values()
            if u["username"] == username
        ),
        None
    )

    if not user or not check_password(password, user["password"]):
        return Response(
            {"error": "Invalid username or password"},
            status=401
        )

    token = secrets.token_urlsafe(32)

    tokens[token] = user["id"]

    return Response({
        "message": "Login successful",
        "user_id": user["id"],
        "username": user["username"],
        "token": token,
        "is_staff": user["is_staff"],
        "is_superuser": user["is_superuser"]
    })


# ==========================================
# ADMIN ACCOUNT
# ==========================================

admin_username = os.environ.get("ADMIN_USERNAME")
admin_password = os.environ.get("ADMIN_PASSWORD")

if admin_username and admin_password:

    users[0] = {
        "id": 0,
        "username": admin_username,
        "email": "",
        "password": make_password(admin_password),
        "is_staff": True,
        "is_superuser": True,
        "date_joined": timezone.now().isoformat()
    }


# ==========================================
# ADMIN DASHBOARD
# ==========================================

@api_view(["GET"])
def admin_dashboard(request):

    user = get_user_from_request(request)

    if not user or not user["is_staff"]:
        return Response(
            {"detail": "Admin access required"},
            status=403
        )

    confirmed = [
        b for b in bookings
        if b["status"] == "CONFIRMED"
    ]

    return Response({
        "total_users": len([
            u for u in users.values()
            if not u["is_staff"]
        ]),
        "total_bookings": len(bookings),
        "confirmed_bookings": len(confirmed),
        "cancelled_bookings": len([
            b for b in bookings
            if b["status"] == "CANCELLED"
        ]),
        "total_revenue": str(
            sum(
                (b["total_amount"] for b in confirmed),
                Decimal("0")
            )
        )
    })


# ==========================================
# ADMIN USERS
# ==========================================

@api_view(["GET"])
def admin_users(request):

    user = get_user_from_request(request)

    if not user or not user["is_staff"]:
        return Response(
            {"detail": "Admin access required"},
            status=403
        )

    result = [
        {
            "id": u["id"],
            "username": u["username"],
            "email": u["email"],
            "date_joined": u["date_joined"]
        }
        for u in users.values()
        if not u["is_staff"]
    ]

    return Response(result)


# ==========================================
# ADMIN BOOKINGS
# ==========================================

@api_view(["GET"])
def admin_bookings(request):

    user = get_user_from_request(request)

    if not user or not user["is_staff"]:
        return Response(
            {"detail": "Admin access required"},
            status=403
        )

    result = [
        format_booking(booking)
        for booking in reversed(bookings)
    ]

    return Response(result)