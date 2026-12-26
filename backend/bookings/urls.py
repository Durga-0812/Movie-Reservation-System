from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [

    # Movie APIs
    path(
        'movies/',
        views.get_movies,
        name='get_movies'
    ),

    path(
        'movies/<int:movie_id>/shows/',
        views.get_movie_shows,
        name='get_movie_shows'
    ),

    path(
        'movies/<int:movie_id>/seats/',
        views.get_available_seats,
        name='get_available_seats'
    ),

    # Theatre APIs
    path(
        'theatres/',
        views.get_theatres,
        name='get_theatres'
    ),

    path(
        'theatres/<int:theatre_id>/screens/',
        views.get_theatre_screens,
        name='get_theatre_screens'
    ),

    # Show APIs
    path(
        'shows/<int:show_id>/seats/',
        views.get_show_seats,
        name='get_show_seats'
    ),

    # Booking APIs
    path(
        'bookings/',
        views.create_booking,
        name='create_booking'
    ),

    path(
        'bookings/<int:booking_id>/',
        views.get_booking_by_id,
        name='get_booking_by_id'
    ),

    path(
        'bookings/<int:booking_id>/cancel/',
        views.cancel_booking,
        name='cancel_booking'
    ),

    path(
        'users/<int:user_id>/bookings/',
        views.get_user_bookings,
        name='get_user_bookings'
    ),

    # Authentication APIs
    path(
        'register/',
        views.register_user,
        name='register'
    ),

    path(
        'login/',
        views.login_user,
        name='login'
    ),

    # Admin Dashboard APIs
    path(
        'admin/dashboard/',
        views.admin_dashboard,
        name='admin_dashboard'
    ),

    path(
        'admin/users/',
        views.admin_users,
        name='admin_users'
    ),

    path(
        'admin/bookings/',
        views.admin_bookings,
        name='admin_bookings'
    ),

]
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )