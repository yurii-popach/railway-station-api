from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    CrewViewSet,
    JourneyViewSet,
    OrderViewSet,
    RegisterView,
    RouteViewSet,
    StationViewSet,
    TrainTypeViewSet,
    TrainViewSet,
)

router = DefaultRouter()
router.register("stations", StationViewSet)
router.register("train-types", TrainTypeViewSet)
router.register("crews", CrewViewSet)
router.register("routes", RouteViewSet)
router.register("trains", TrainViewSet)
router.register("journeys", JourneyViewSet)
router.register("orders", OrderViewSet, basename="order")

urlpatterns = [
    path("user/register/", RegisterView.as_view(), name="register"),
    path("", include(router.urls)),
]
