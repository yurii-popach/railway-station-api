from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.response import Response
from rest_framework.test import APITestCase

from .models import (
    Journey,
    Route,
    Station,
    Train,
    TrainType,
)

STATIONS_URL = "/api/stations/"
JOURNEYS_URL = "/api/journeys/"
ORDERS_URL = "/api/orders/"


def taken_seats_url(journey_id: int) -> str:
    return f"/api/journeys/{journey_id}/taken-seats/"


class StationApiTestCase(APITestCase):
    def setUp(self) -> None:
        user_model = get_user_model()
        self.user = user_model.objects.create_user(
            email="user@test.com", password="testpass123"
        )
        self.other_user = user_model.objects.create_user(
            email="other@test.com", password="testpass123"
        )
        self.admin = user_model.objects.create_superuser(
            email="admin@test.com", password="testpass123"
        )

        self.kyiv = Station.objects.create(
            name="Kyiv", latitude=50.44, longitude=30.49
        )
        self.lviv = Station.objects.create(
            name="Lviv", latitude=49.84, longitude=24.02
        )
        self.odesa = Station.objects.create(
            name="Odesa", latitude=46.48, longitude=30.73
        )
        self.route = Route.objects.create(
            source=self.kyiv, destination=self.lviv, distance=540
        )
        self.other_route = Route.objects.create(
            source=self.odesa, destination=self.lviv, distance=790
        )
        train_type = TrainType.objects.create(name="Intercity")
        self.train = Train.objects.create(
            name="705K",
            cargo_num=2,
            places_in_cargo=10,
            train_type=train_type,
        )
        self.journey = Journey.objects.create(
            route=self.route,
            train=self.train,
            departure_time="2027-01-10T08:00:00Z",
            arrival_time="2027-01-10T13:00:00Z",
        )

    def book(self, cargo: int, seat: int) -> Response:
        payload = {
            "tickets": [
                {"journey": self.journey.id, "cargo": cargo, "seat": seat}
            ]
        }
        return self.client.post(ORDERS_URL, payload, format="json")


class PermissionTests(StationApiTestCase):
    def test_guest_can_read_stations(self) -> None:
        response = self.client.get(STATIONS_URL)
        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_guest_cannot_create_station(self) -> None:
        response = self.client.post(
            STATIONS_URL,
            {"name": "Kharkiv", "latitude": 49.99, "longitude": 36.23},
        )
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_user_cannot_create_station(self) -> None:
        self.client.force_authenticate(self.user)
        response = self.client.post(
            STATIONS_URL,
            {"name": "Kharkiv", "latitude": 49.99, "longitude": 36.23},
        )
        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_admin_can_create_station(self) -> None:
        self.client.force_authenticate(self.admin)
        response = self.client.post(
            STATIONS_URL,
            {"name": "Kharkiv", "latitude": 49.99, "longitude": 36.23},
        )
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(Station.objects.filter(name="Kharkiv").exists())

    def test_orders_require_authentication(self) -> None:
        response = self.client.get(ORDERS_URL)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)


class JourneyTests(StationApiTestCase):
    def test_filter_journeys_by_source(self) -> None:
        Journey.objects.create(
            route=self.other_route,
            train=self.train,
            departure_time="2027-01-12T08:00:00Z",
            arrival_time="2027-01-12T20:00:00Z",
        )
        response = self.client.get(JOURNEYS_URL, {"source": self.kyiv.id})
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data["results"]), 1)
        self.assertEqual(
            response.data["results"][0]["id"], self.journey.id
        )

    def test_arrival_must_be_after_departure(self) -> None:
        self.client.force_authenticate(self.admin)
        response = self.client.post(
            JOURNEYS_URL,
            {
                "route": self.route.id,
                "train": self.train.id,
                "departure_time": "2027-02-01T10:00:00Z",
                "arrival_time": "2027-02-01T09:00:00Z",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_train_cannot_have_overlapping_journeys(self) -> None:
        self.client.force_authenticate(self.admin)
        response = self.client.post(
            JOURNEYS_URL,
            {
                "route": self.other_route.id,
                "train": self.train.id,
                "departure_time": "2027-01-10T10:00:00Z",
                "arrival_time": "2027-01-10T15:00:00Z",
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_route_stations_must_differ(self) -> None:
        self.client.force_authenticate(self.admin)
        response = self.client.post(
            "/api/routes/",
            {
                "source": self.kyiv.id,
                "destination": self.kyiv.id,
                "distance": 10,
            },
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)


class OrderTests(StationApiTestCase):
    def test_create_order_and_taken_seats(self) -> None:
        self.client.force_authenticate(self.user)
        response = self.book(cargo=1, seat=3)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        seats = self.client.get(taken_seats_url(self.journey.id))
        self.assertEqual(seats.status_code, status.HTTP_200_OK)
        self.assertEqual(
            seats.data["taken_seats"], [{"cargo": 1, "seat": 3}]
        )

    def test_seat_cannot_be_booked_twice(self) -> None:
        self.client.force_authenticate(self.user)
        self.assertEqual(
            self.book(cargo=1, seat=3).status_code, status.HTTP_201_CREATED
        )
        self.client.force_authenticate(self.other_user)
        response = self.book(cargo=1, seat=3)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_cargo_out_of_range(self) -> None:
        self.client.force_authenticate(self.user)
        response = self.book(cargo=3, seat=1)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_seat_out_of_range(self) -> None:
        self.client.force_authenticate(self.user)
        response = self.book(cargo=1, seat=11)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_order_requires_tickets(self) -> None:
        self.client.force_authenticate(self.user)
        response = self.client.post(ORDERS_URL, {"tickets": []}, format="json")
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_user_sees_only_own_orders(self) -> None:
        self.client.force_authenticate(self.user)
        self.book(cargo=1, seat=1)

        self.client.force_authenticate(self.other_user)
        response = self.client.get(ORDERS_URL)
        self.assertEqual(len(response.data["results"]), 0)

        self.client.force_authenticate(self.admin)
        response = self.client.get(ORDERS_URL)
        self.assertEqual(len(response.data["results"]), 1)
