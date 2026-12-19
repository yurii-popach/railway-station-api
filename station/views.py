from django.db.models import QuerySet
from rest_framework import generics, status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.request import Request
from rest_framework.response import Response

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
from .permissions import IsAdminOrReadOnly
from .serializers import (
    CrewSerializer,
    JourneySerializer,
    OrderSerializer,
    RouteSerializer,
    StationSerializer,
    TrainSerializer,
    TrainTypeSerializer,
    UserRegisterSerializer,
)


class RegisterView(generics.CreateAPIView):
    serializer_class = UserRegisterSerializer
    permission_classes = (AllowAny,)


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
        source = self.request.query_params.get("source")
        destination = self.request.query_params.get("destination")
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
        train_type = self.request.query_params.get("train_type")
        if train_type:
            queryset = queryset.filter(train_type_id=train_type)
        return queryset


class JourneyViewSet(viewsets.ModelViewSet):
    queryset = Journey.objects.select_related(
        "route__source", "route__destination", "train__train_type"
    ).prefetch_related("crew", "tickets")
    serializer_class = JourneySerializer
    permission_classes = (IsAdminOrReadOnly,)

    def get_queryset(self) -> QuerySet:
        queryset = super().get_queryset()
        params = self.request.query_params
        if params.get("source"):
            queryset = queryset.filter(route__source_id=params["source"])
        if params.get("destination"):
            queryset = queryset.filter(
                route__destination_id=params["destination"]
            )
        if params.get("train"):
            queryset = queryset.filter(train_id=params["train"])
        if params.get("train_type"):
            queryset = queryset.filter(
                train__train_type_id=params["train_type"]
            )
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
