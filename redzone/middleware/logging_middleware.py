import json

from fastapi import Request
from microgue.utils import mask_fields_in_data
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.responses import Response

from ..utils.logger import logger


class LoggingMiddleware(BaseHTTPMiddleware):
    mask_data_fields: list = [
        "client_secret",
        "client_assertion",
        "password",
        "access_token",
    ]

    async def dispatch(self, request: Request, call_next) -> Response:
        # log the request
        logger.debug("Request Received", priority=1)
        logger.debug(f"method: {request.method}")
        logger.debug(f"url: {request.url}")
        request_headers = dict(request.headers)
        if "authorization" in request_headers:
            request_headers["authorization"] = "*****"
        logger.debug(f"headers: {request_headers}")
        try:
            request_body = json.loads(await request.body())
        except json.JSONDecodeError:
            request_body = {}
        logger.debug(f"body: {mask_fields_in_data(request_body, self.mask_data_fields)}")

        # get the response
        response = await call_next(request)

        # get the response body
        response_body = b""
        async for chunk in response.body_iterator:
            response_body += chunk

        try:
            response_data = json.loads(response_body)
        except ValueError:
            response_data = response_body.decode()

        # log the response
        logger.debug("Response Sent", priority=1)
        logger.debug(f"status: {response.status_code}")
        logger.debug(f"headers: {dict(response.headers)}")
        logger.debug(f"body: {mask_fields_in_data(response_data, self.mask_data_fields)}")

        return Response(
            content=response_body,
            status_code=response.status_code,
            headers=response.headers,
            media_type=response.media_type,
        )
