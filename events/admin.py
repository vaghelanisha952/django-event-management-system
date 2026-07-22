from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group, User
from django.utils.html import format_html

from .models import Booking, Event, UserProfile


admin.site.unregister(User)
admin.site.unregister(Group)


class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    extra = 0
    max_num = 1
    fields = (
        "logo",
        "logo_preview",
    )
    readonly_fields = (
        "logo_preview",
    )

    def logo_preview(self, obj):
        if obj and obj.logo:
            return format_html(
                '<img src="{}" style="width:70px;height:70px;'
                'object-fit:cover;border-radius:50%;'
                'border:1px solid #d1d5db;background:#fff;" />',
                obj.logo.url,
            )

        return "No logo uploaded"

    logo_preview.short_description = "Current logo"


@admin.register(User)
class EventHubUserAdmin(UserAdmin):
    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_active",
        "is_staff",
    )
    list_filter = (
        "is_active",
        "is_staff",
    )
    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
    )
    ordering = (
        "username",
    )
    inlines = (
        UserProfileInline,
    )

    fieldsets = (
        (
            "Account details",
            {
                "fields": (
                    "username",
                    "first_name",
                    "last_name",
                    "email",
                )
            },
        ),
        (
            "Access",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                )
            },
        ),
        (
            "Dates",
            {
                "fields": (
                    "last_login",
                    "date_joined",
                )
            },
        ),
    )
    readonly_fields = (
        "last_login",
        "date_joined",
    )

    add_fieldsets = (
        (
            "Create user",
            {
                "classes": (
                    "wide",
                ),
                "fields": (
                    "username",
                    "password1",
                    "password2",
                    "first_name",
                    "last_name",
                    "email",
                    "is_active",
                    "is_staff",
                ),
            },
        ),
    )


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title",
        "category",
        "event_date",
        "event_time",
        "venue",
        "total_seats",
        "ticket_price",
    )

    list_filter = (
        "category",
        "event_date",
    )

    search_fields = (
        "title",
        "venue",
        "description",
    )

    ordering = (
        "-event_date",
    )

    list_per_page = 20


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = (
        "customer_name",
        "event",
        "number_of_tickets",
        "status",
        "email",
        "booked_at",
    )

    list_filter = (
        "status",
        "event",
        "booked_at",
    )

    search_fields = (
        "customer_name",
        "email",
        "phone",
        "event__title",
    )

    ordering = (
        "-booked_at",
    )

    list_editable = (
        "status",
    )

    list_per_page = 20
