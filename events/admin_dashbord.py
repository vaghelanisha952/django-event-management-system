from django.contrib import admin
from django.contrib.auth.models import User
from django.db.models import (
    Count,
    DecimalField,
    ExpressionWrapper,
    F,
    Sum,
)
from django.db.models.functions import TruncMonth
from django.shortcuts import render

from .models import Booking, Event


@admin.site.admin_view
def admin_dashboard(request):
    total_events = Event.objects.count()
    total_bookings = Booking.objects.count()

    confirmed_bookings = Booking.objects.filter(
        status="Confirmed"
    ).count()

    pending_bookings = Booking.objects.filter(
        status="Pending"
    ).count()

    cancelled_bookings = Booking.objects.filter(
        status="Cancelled"
    ).count()

    registered_users = User.objects.filter(
        is_staff=False
    ).count()

    revenue_expression = ExpressionWrapper(
        F("number_of_tickets") * F("event__ticket_price"),
        output_field=DecimalField(
            max_digits=12,
            decimal_places=2,
        ),
    )

    total_revenue = (
        Booking.objects.filter(
            status="Confirmed"
        ).aggregate(
            total=Sum(revenue_expression)
        )["total"]
        or 0
    )

    monthly_records = (
        Booking.objects.annotate(
            month=TruncMonth("booked_at")
        )
        .values("month")
        .annotate(total=Count("id"))
        .order_by("month")
    )

    monthly_labels = [
        record["month"].strftime("%b %Y")
        for record in monthly_records
        if record["month"]
    ]

    monthly_values = [
        record["total"]
        for record in monthly_records
        if record["month"]
    ]

    booking_status_labels = [
        "Confirmed",
        "Pending",
        "Cancelled",
    ]

    booking_status_values = [
        confirmed_bookings,
        pending_bookings,
        cancelled_bookings,
    ]

    recent_bookings = (
        Booking.objects.select_related(
            "event",
            "user",
        )
        .order_by("-booked_at")[:8]
    )

    context = {
        **admin.site.each_context(request),

        "title": "EventHub Dashboard",

        "total_events": total_events,
        "total_bookings": total_bookings,
        "confirmed_bookings": confirmed_bookings,
        "pending_bookings": pending_bookings,
        "cancelled_bookings": cancelled_bookings,
        "registered_users": registered_users,
        "total_revenue": total_revenue,

        "monthly_labels": monthly_labels,
        "monthly_values": monthly_values,

        "booking_status_labels": booking_status_labels,
        "booking_status_values": booking_status_values,

        "recent_bookings": recent_bookings,
    }

    return render(
        request,
        "admin/custom_dashboard.html",
        context,
    )