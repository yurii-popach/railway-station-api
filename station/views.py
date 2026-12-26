from django.db.models import QuerySet
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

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
from station.permissions import IsAdminOrReadOnly
from station.serializers import (
    CrewSerializer,
    JourneySerializer,
    OrderSerializer,
    RouteSerializer,
    StationSerializer,
    TrainSerializer,
    TrainTypeSerializer,
)

MAX_ID = 2_147_483_647


def get_id_param(request: Request, name: str) -> int | None:
    value = request.query_params.get(name)
    if value in (None, ""):
        return None
    try:
        number = int(value)
    except ValueError:
        number = 0
    if not 1 <= number <= MAX_ID:
        raise ValidationError({name: "Must be a positive integer id."})
    return number


class StationViewSet(viewsets.ModelViewSet):
    queryset = Station.objects.all()
    serializer_class = StationSerializer
    permission_classes = (IsAdminOrReadOnly,)
    search_fields = ("name",)


class TrainTypeViewSet(viewsets.ModelViewSet):
    queryset = TrainType.objects.all()
    serializer_class = TrainTypeSerializer
    permission_classes = (IsAdminOrReadOnly,)


class CrewViewSet(viewsets.ModelViewSet):
    queryset = Crew.objects.all()
    serializer_class = CrewSerializer
    permission_classes = (IsAdminOrReadOnly,)


class RouteViewSet(viewsets.ModelViewSet):
    queryset = Route.objects.select_related("source", "destination")
    serializer_class = RouteSerializer
    permission_classes = (IsAdminOrReadOnly,)

    def get_queryset(self) -> QuerySet:
        queryset = super().get_queryset()
        source = get_id_param(self.request, "source")
        destination = get_id_param(self.request, "destination")
        if source:
            queryset = queryset.filter(source_id=source)
        if destination:
            queryset = queryset.filter(destination_id=destination)
        return queryset


class TrainViewSet(viewsets.ModelViewSet):
    queryset = Train.objects.select_related("train_type")
    serializer_class = TrainSerializer
    permission_classes = (IsAdminOrReadOnly,)

    def get_queryset(self) -> QuerySet:
        queryset = super().get_queryset()
        train_type = get_id_param(self.request, "train_type")
        if train_type:
            queryset = queryset.filter(train_type_id=train_type)
        return queryset


class JourneyViewSet(viewsets.ModelViewSet):
    queryset = Journey.objects.select_related(
        "route__source",
        "route__destination",
        "train",
        "train__train_type",
    ).prefetch_related("crew")
    serializer_class = JourneySerializer
    permission_classes = (IsAdminOrReadOnly,)

    def get_queryset(self) -> QuerySet:
        queryset = super().get_queryset()
        source = get_id_param(self.request, "source")
        destination = get_id_param(self.request, "destination")
        train = get_id_param(self.request, "train")
        train_type = get_id_param(self.request, "train_type")
        if source:
            queryset = queryset.filter(route__source_id=source)
        if destination:
            queryset = queryset.filter(route__destination_id=destination)
        if train:
            queryset = queryset.filter(train_id=train)
        if train_type:
            queryset = queryset.filter(train__train_type_id=train_type)
        return queryset

    @action(detail=True, methods=["get"], url_path="taken-seats")
    def taken_seats(self, request: Request, pk: int | None = None) -> Response:
        journey = self.get_object()
        seats = list(
            Ticket.objects.filter(journey=journey).values("cargo", "seat")
        )
        return Response(
            {"journey_id": journey.id, "taken_seats": seats},
            status=status.HTTP_200_OK,
        )


class OrderViewSet(viewsets.ModelViewSet):
    serializer_class = OrderSerializer
    permission_classes = (IsAuthenticated,)
    http_method_names = ("get", "post", "delete", "head", "options")

    def get_queryset(self) -> QuerySet:
        user = self.request.user
        queryset = Order.objects.prefetch_related("tickets__journey")
        if user.is_staff:
            return queryset
        return queryset.filter(user=user)
