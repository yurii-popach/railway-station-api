from typing import Any

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from .models import (
    Crew,
    Journey,
    Order,
    Route,
    Station,
    Ticket,
    Train,
    TrainType,
)

User = get_user_model()


class UserRegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ("id", "email", "password")

    def validate_password(self, value: str) -> str:
        user = User(email=self.initial_data.get("email", ""))
        try:
            validate_password(value, user=user)
        except DjangoValidationError as exc:
            raise ValidationError(list(exc.messages)) from exc
        return value

    def create(self, validated_data: dict[str, Any]) -> Any:
        return User.objects.create_user(**validated_data)


class StationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Station
        fields = ("id", "name", "latitude", "longitude")


class TrainTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = TrainType
        fields = ("id", "name")


class CrewSerializer(serializers.ModelSerializer):
    class Meta:
        model = Crew
        fields = ("id", "first_name", "last_name")


class RouteSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(source="source.name", read_only=True)
    destination_name = serializers.CharField(
        source="destination.name", read_only=True
    )

    class Meta:
        model = Route
        fields = (
            "id",
            "source",
            "source_name",
            "destination",
            "destination_name",
            "distance",
        )

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        source = attrs.get("source", getattr(self.instance, "source", None))
        destination = attrs.get(
            "destination", getattr(self.instance, "destination", None)
        )
        distance = attrs.get(
            "distance", getattr(self.instance, "distance", None)
        )
        if source and destination and source == destination:
            raise ValidationError(
                "Source and destination stations must be different."
            )
        if distance is not None and distance <= 0:
            raise ValidationError("Distance must be greater than 0.")
        return attrs


class TrainSerializer(serializers.ModelSerializer):
    train_type_name = serializers.CharField(
        source="train_type.name", read_only=True
    )

    class Meta:
        model = Train
        fields = (
            "id",
            "name",
            "cargo_num",
            "places_in_cargo",
            "train_type",
            "train_type_name",
        )


class JourneySerializer(serializers.ModelSerializer):
    route_title = serializers.CharField(
        source="route.__str__", read_only=True
    )
    train_name = serializers.CharField(source="train.name", read_only=True)

    class Meta:
        model = Journey
        fields = (
            "id",
            "route",
            "route_title",
            "train",
            "train_name",
            "crew",
            "departure_time",
            "arrival_time",
        )

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        departure = attrs.get(
            "departure_time", getattr(self.instance, "departure_time", None)
        )
        arrival = attrs.get(
            "arrival_time", getattr(self.instance, "arrival_time", None)
        )
        train = attrs.get("train", getattr(self.instance, "train", None))

        if departure and arrival and arrival <= departure:
            raise ValidationError(
                "Arrival time must be later than departure time."
            )

        if train and departure and arrival:
            qs = Journey.objects.filter(
                train=train,
                departure_time__lt=arrival,
                arrival_time__gt=departure,
            )
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise ValidationError(
                    "Train already has an overlapping journey."
                )
        return attrs


class TicketSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket
        fields = ("id", "cargo", "seat", "journey")


class OrderSerializer(serializers.ModelSerializer):
    tickets = TicketSerializer(many=True)

    class Meta:
        model = Order
        fields = ("id", "created_at", "tickets")
        read_only_fields = ("id", "created_at")

    def validate_tickets(
        self, tickets: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        if not tickets:
            raise ValidationError("Order must contain at least one ticket.")

        seen = set()
        for ticket in tickets:
            key = (ticket["journey"].id, ticket["cargo"], ticket["seat"])
            if key in seen:
                raise ValidationError("Duplicate seat in the same order.")
            seen.add(key)

            train = ticket["journey"].train
            if not (1 <= ticket["cargo"] <= train.cargo_num):
                raise ValidationError(
                    f"Cargo must be between 1 and {train.cargo_num}."
                )
            if not (1 <= ticket["seat"] <= train.places_in_cargo):
                raise ValidationError(
                    f"Seat must be between 1 and {train.places_in_cargo}."
                )
            if Ticket.objects.filter(
                journey=ticket["journey"],
                cargo=ticket["cargo"],
                seat=ticket["seat"],
            ).exists():
                raise ValidationError(
                    f"Seat {ticket['seat']} in cargo {ticket['cargo']} "
                    "is already taken."
                )
        return tickets

    def create(self, validated_data: dict[str, Any]) -> Order:
        tickets_data = validated_data.pop("tickets")
        try:
            with transaction.atomic():
                order = Order.objects.create(
                    user=self.context["request"].user, **validated_data
                )
                for ticket_data in tickets_data:
                    Ticket.objects.create(order=order, **ticket_data)
        except IntegrityError as exc:
            raise ValidationError(
                "One or more seats are already taken for this journey."
            ) from exc
        except DjangoValidationError as exc:
            raise ValidationError(list(exc.messages)) from exc
        return order
