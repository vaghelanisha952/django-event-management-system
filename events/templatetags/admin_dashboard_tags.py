from django import template
from django.contrib.auth.models import User
from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum
from django.db.models.functions import TruncMonth

from events.models import Booking, Event

register = template.Library()

@register.simple_tag
def get_admin_dashboard_data():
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
        is_superuser=False
    ).count()

    revenue_expression = ExpressionWrapper(
        F("number_of_tickets") * F("event__ticket_price"),
        output_field=DecimalField(
            max_digits=12,
            decimal_places=2,
        ),
    )

    revenue_result = Booking.objects.filter(
        status="Confirmed"
    ).aggregate(
        total=Sum(revenue_expression)
    )

    total_revenue = revenue_result["total"] or 0

    monthly_queryset = (
        Booking.objects.annotate(
            month=TruncMonth("booked_at")
        )
        .values("month")
        .annotate(total=Count("id"))
        .order_by("month")
    )

    monthly_labels = []
    monthly_values = []

    for record in monthly_queryset:
        if record["month"]:
            monthly_labels.append(
                record["month"].strftime("%b %Y")
            )
            monthly_values.append(record["total"])

    recent_bookings = (
        Booking.objects.select_related(
            "event",
            "user",
        )
        .order_by("-booked_at")[:8]
    )

    return {
        "total_events": total_events,
        "total_bookings": total_bookings,
        "confirmed_bookings": confirmed_bookings,
        "pending_bookings": pending_bookings,
        "cancelled_bookings": cancelled_bookings,
        "registered_users": registered_users,
        "total_revenue": total_revenue,
        "monthly_labels": monthly_labels,
        "monthly_values": monthly_values,
        "status_labels": [
            "Confirmed",
            "Pending",
            "Cancelled",
        ],
        "status_values": [
            confirmed_bookings,
            pending_bookings,
            cancelled_bookings,
        ],
        "recent_bookings": recent_bookings,
    }