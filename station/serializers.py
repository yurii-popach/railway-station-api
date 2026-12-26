from copy import copy
from typing import Any

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from station.models import (
    Crew,
    Journey,
    Order,
    Route,
    Station,
    Ticket,
    Train,
    TrainType,
)


class ModelCleanMixin:
    """Validate with model clean()."""

    def validate(self, attrs: dict[str, Any]) -> dict[str, Any]:
        attrs = super().validate(attrs)
        model = self.Meta.model
        if self.instance is not None:
            instance = copy(self.instance)
        else:
            instance = model()
        many_to_many = {field.name for field in model._meta.many_to_many}
        for name, value in attrs.items():
            if name not in many_to_many:
                setattr(instance, name, value)
        try:
            instance.clean()
        except DjangoValidationError as exc:
            raise ValidationError(exc.messages) from exc
        return attrs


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


class RouteSerializer(ModelCleanMixin, serializers.ModelSerializer):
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


class JourneySerializer(ModelCleanMixin, serializers.ModelSerializer):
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
        for ticket_data in tickets:
            key = (
                ticket_data["journey"].id,
                ticket_data["cargo"],
                ticket_data["seat"],
            )
            if key in seen:
                raise ValidationError("Duplicate seat in the same order.")
            seen.add(key)
            try:
                Ticket(**ticket_data).clean()
            except DjangoValidationError as exc:
                raise ValidationError(exc.messages) from exc
        return tickets

    def create(self, validated_data: dict[str, Any]) -> Order:
        tickets_data = validated_data.pop("tickets")
        try:
            with transaction.atomic():
                order = Order.objects.create(
                    user=self.context["request"].user, **validated_data
                )
                tickets = [
                    Ticket(order=order, **ticket_data)
                    for ticket_data in tickets_data
                ]
                Ticket.objects.bulk_create(tickets)
        except IntegrityError as exc:
            raise ValidationError(
                "One of the selected seats is already taken."
            ) from exc
        return order
