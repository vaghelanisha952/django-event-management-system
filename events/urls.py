from django.urls import path

from . import views


urlpatterns = [
    path("", views.home, name="home"),

    path(
        "event/<int:event_id>/",
        views.event_detail,
        name="event_detail",
    ),

    path(
        "event/<int:event_id>/book/",
        views.book_event,
        name="book_event",
    ),

    path(
        "booking-success/",
        views.booking_success,
        name="booking_success",
    ),

    path(
        "register/",
        views.register_view,
        name="register",
    ),

    path(
        "login/",
        views.login_view,
        name="login",
    ),

    path(
        "logout/",
        views.logout_view,
        name="logout",
    ),

    path(
    "my-bookings/",
    views.my_bookings,
    name="my_bookings",


),
    
    path("register/", views.register_view, name="register"),
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("my-bookings/", views.my_bookings, name="my_bookings"),
    path("about/", views.about, name="about"),
    path("contact/", views.contact, name="contact"),



path(
    "about/",
    views.about,
    name="about",
),

path(
    "contact/",
    views.contact,
    name="contact",
),
]