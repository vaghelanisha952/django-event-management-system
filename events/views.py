from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookingForm
from .forms import RegisterForm
from .models import Booking, Event


def home(request):
    events = Event.objects.all()

    search = request.GET.get("search", "").strip()
    category = request.GET.get("category", "").strip()

    if search:
        events = events.filter(title__icontains=search)

    if category:
        events = events.filter(category__iexact=category)

    context = {
        "events": events,
        "search": search,
        "selected_category": category,
    }

    return render(
        request,
        "events/index.html",
        context,
    )


def event_detail(request, event_id):
    event = get_object_or_404(
        Event,
        id=event_id,
    )

    confirmed_bookings = Booking.objects.filter(
        event=event,
        status="Confirmed",
    )

    booked_seats = sum(
        booking.number_of_tickets
        for booking in confirmed_bookings
    )

    available_seats = max(
        event.total_seats - booked_seats,
        0,
    )

    context = {
        "event": event,
        "booked_seats": booked_seats,
        "available_seats": available_seats,
    }

    return render(
        request,
        "events/event_detail.html",
        context,
    )


def book_event(request, event_id):
    event = get_object_or_404(
        Event,
        id=event_id,
    )

    confirmed_bookings = Booking.objects.filter(
        event=event,
        status="Confirmed",
    )

    booked_seats = sum(
        booking.number_of_tickets
        for booking in confirmed_bookings
    )

    available_seats = max(
        event.total_seats - booked_seats,
        0,
    )

    if available_seats <= 0:
        messages.error(
            request,
            "This event is sold out.",
        )

        return redirect(
            "event_detail",
            event_id=event.id,
        )

    if request.method == "POST":
        form = BookingForm(request.POST)

        if form.is_valid():
            requested_tickets = form.cleaned_data[
                "number_of_tickets"
            ]

            if requested_tickets > available_seats:
                form.add_error(
                    "number_of_tickets",
                    f"Only {available_seats} seat(s) are available.",
                )

            else:
                booking = form.save(commit=False)
                booking.event = event

                if request.user.is_authenticated:
                    booking.user = request.user

                booking.save()

                send_mail(
                    subject="Event Booking Received",
                    message=(
                        f"Hello {booking.customer_name},\n\n"
                        f"Your booking has been received.\n\n"
                        f"Event: {event.title}\n"
                        f"Date: {event.event_date}\n"
                        f"Time: {event.event_time}\n"
                        f"Venue: {event.venue}\n"
                        f"Tickets: {booking.number_of_tickets}\n"
                        f"Status: {booking.status}\n\n"
                        f"Thank you for booking with EventHub."
                    ),
                    from_email=None,
                    recipient_list=[booking.email],
                    fail_silently=False,
                )

                return redirect("booking_success")

    else:
        form = BookingForm()

    return render(
        request,
        "events/book_event.html",
        {
            "form": form,
            "event": event,
            "available_seats": available_seats,
        },
    )


def booking_success(request):
    return render(
        request,
        "events/booking_success.html",
    )


def register_view(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)

            return redirect("home")

    else:
        form = RegisterForm()

    return render(
        request,
        "events/register.html",
        {"form": form},
    )


def login_view(request):
    if request.method == "POST":
        form = AuthenticationForm(
            request,
            data=request.POST,
        )

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            next_url = request.GET.get("next")

            if next_url:
                return redirect(next_url)

            if user.is_staff:
                return redirect("/admin/")

            return redirect("home")

    else:
        form = AuthenticationForm()

    return render(
        request,
        "events/login.html",
        {"form": form},
    )


def logout_view(request):
    logout(request)

    return redirect("home")


@login_required
def my_bookings(request):

    if request.user.is_superuser:
        bookings = Booking.objects.select_related(
            "event",
            "user"
        ).order_by("-booked_at")

    else:
        bookings = request.user.bookings.select_related(
            "event"
        ).order_by("-booked_at")

    return render(
        request,
        "events/my_bookings.html",
        {
            "bookings": bookings,
            "is_admin_view": request.user.is_superuser,
        },
    )


def about(request):
    return render(
        request,
        "events/about.html",
    )


def contact(request):
    return render(
        request,
        "events/contact.html",
    )
