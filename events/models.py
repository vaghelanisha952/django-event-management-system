from django.db import models
from django.contrib.auth.models import User

class Event(models.Model):

    CATEGORY_CHOICES = [
        ("Workshop", "Workshop"),
        ("Conference", "Conference"),
        ("Seminar", "Seminar"),
        ("Festival", "Festival"),
    ]

    title = models.CharField(max_length=100)
    description = models.TextField()
    event_date = models.DateField()
    event_time = models.TimeField()
    venue = models.CharField(max_length=100)

    category = models.CharField(
        max_length=50,
        choices=CATEGORY_CHOICES,
        default="Workshop"
    )

    total_seats = models.PositiveIntegerField(
    default=100
    )

    ticket_price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    image = models.ImageField(
        upload_to="events/",
        blank=True,
        null=True
    )

    def __str__(self):
        return self.title


class Booking(models.Model):

    STATUS_CHOICES = [
    ("Pending", "Pending"),
    ("Confirmed", "Confirmed"),
    ("Cancelled", "Cancelled"),
]

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="Pending"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="bookings",
        null=True,
        blank=True
    )

    event = models.ForeignKey(
        Event,
        on_delete=models.CASCADE,
        related_name="bookings"
    )

    customer_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=15)
    number_of_tickets = models.PositiveIntegerField(default=1)
    booked_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.customer_name} - {self.event.title}"


class UserProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile"
    )

    logo = models.FileField(
        upload_to="user_logos/",
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.user.username} profile"
    
    
