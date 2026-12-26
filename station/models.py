from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class Station(models.Model):
    name = models.CharField(max_length=255, unique=True)
    latitude = models.FloatField()
    longitude = models.FloatField()

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Route(models.Model):
    source = models.ForeignKey(
        Station, on_delete=models.PROTECT, related_name="routes_from"
    )
    destination = models.ForeignKey(
        Station, on_delete=models.PROTECT, related_name="routes_to"
    )
    distance = models.PositiveIntegerField()

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(
                fields=["source", "destination"],
                name="unique_route_source_destination",
            ),
            models.CheckConstraint(
                condition=~models.Q(source=models.F("destination")),
                name="route_source_not_equal_destination",
            ),
            models.CheckConstraint(
                condition=models.Q(distance__gt=0),
                name="route_distance_gt_zero",
            ),
        ]

    def clean(self) -> None:
        if (
            self.source_id
            and self.destination_id
            and self.source_id == self.destination_id
        ):
            raise ValidationError(
                "Source and destination stations must be different."
            )
        if self.distance is not None and self.distance <= 0:
            raise ValidationError("Distance must be greater than 0.")

    def __str__(self) -> str:
        return f"{self.source.name} -> {self.destination.name}"


class TrainType(models.Model):
    name = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Train(models.Model):
    name = models.CharField(max_length=255, unique=True)
    cargo_num = models.PositiveIntegerField()
    places_in_cargo = models.PositiveIntegerField()
    train_type = models.ForeignKey(
        TrainType, on_delete=models.PROTECT, related_name="trains"
    )

    class Meta:
        ordering = ["name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.train_type.name})"


class Crew(models.Model):
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    class Meta:
        ordering = ["last_name", "first_name", "id"]

    def __str__(self) -> str:
        return f"{self.first_name} {self.last_name}"


class Journey(models.Model):
    route = models.ForeignKey(
        Route, on_delete=models.PROTECT, related_name="journeys"
    )
    train = models.ForeignKey(
        Train, on_delete=models.PROTECT, related_name="journeys"
    )
    crew = models.ManyToManyField(
        Crew, related_name="journeys", blank=True
    )
    departure_time = models.DateTimeField()
    arrival_time = models.DateTimeField()

    class Meta:
        ordering = ["departure_time", "id"]

    def clean(self) -> None:
        if self.departure_time and self.arrival_time:
            if self.arrival_time <= self.departure_time:
                raise ValidationError(
                    "Arrival time must be later than departure time."
                )
        if self.train_id and self.departure_time and self.arrival_time:
            overlapping = Journey.objects.filter(
                train_id=self.train_id,
                departure_time__lt=self.arrival_time,
                arrival_time__gt=self.departure_time,
            )
            if self.pk:
                overlapping = overlapping.exclude(pk=self.pk)
            if overlapping.exists():
                raise ValidationError(
                    "This train already has an overlapping journey."
                )

    def __str__(self) -> str:
        return f"{self.route} ({self.departure_time:%Y-%m-%d %H:%M})"


class Order(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="orders",
    )

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Order #{self.id}"


class Ticket(models.Model):
    cargo = models.PositiveIntegerField()
    seat = models.PositiveIntegerField()
    journey = models.ForeignKey(
        Journey, on_delete=models.PROTECT, related_name="tickets"
    )
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="tickets"
    )

    class Meta:
        ordering = ["cargo", "seat"]
        constraints = [
            models.UniqueConstraint(
                fields=["journey", "cargo", "seat"],
                name="unique_ticket_seat_per_journey",
            )
        ]

    def clean(self) -> None:
        journey = getattr(self, "journey", None)
        if self.journey_id and journey is not None:
            train = journey.train
            if not (1 <= self.cargo <= train.cargo_num):
                raise ValidationError(
                    f"Cargo must be between 1 and {train.cargo_num}."
                )
            if not (1 <= self.seat <= train.places_in_cargo):
                raise ValidationError(
                    f"Seat must be between 1 and {train.places_in_cargo}."
                )

    def __str__(self) -> str:
        return f"Cargo {self.cargo}, Seat {self.seat}"
