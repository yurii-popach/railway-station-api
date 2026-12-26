from django.contrib import admin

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

admin.site.register(
    [Station, Route, TrainType, Train, Crew, Journey, Order, Ticket]
)
