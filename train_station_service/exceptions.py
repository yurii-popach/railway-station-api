from django.db.models.deletion import ProtectedError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None and isinstance(exc, ProtectedError):
        return Response(
            {
                "detail": (
                    "Cannot delete this object because it is referenced "
                    "by other records."
                )
            },
            status=status.HTTP_409_CONFLICT,
        )

    return response
