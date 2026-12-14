import json

from fastapi import Request, Response
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.routing import APIRoute


class SafeValidationRoute(APIRoute):
    def get_route_handler(self):
        handle = super().get_route_handler()

        async def handle_request(request: Request) -> Response:
            try:
                return await handle(request)
            except RequestValidationError as exc:
                try:
                    return await request_validation_exception_handler(request, exc)
                except (ValueError, RecursionError):
                    # Omitir entradas no codificables o demasiado profundas.
                    return _safe_validation_response(exc)

        return handle_request


def _safe_validation_response(exc: RequestValidationError) -> Response:
    detail = [
        {key: error[key] for key in ("type", "loc", "msg")} for error in exc.errors()
    ]
    return Response(
        json.dumps({"detail": detail}, ensure_ascii=True),
        status_code=422,
        media_type="application/json",
    )
