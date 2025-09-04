"""
Manejo centralizado de errores con HTTPException y logging.
"""
from __future__ import annotations

import logging
from fastapi import HTTPException, status

logger = logging.getLogger("todo_app")


def not_found(detail: str = "Resource not found") -> HTTPException:
    logger.warning("Not found: %s", detail)
    return HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=detail)


def forbidden(detail: str = "Forbidden") -> HTTPException:
    logger.warning("Forbidden: %s", detail)
    return HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=detail)


def bad_request(detail: str = "Bad request") -> HTTPException:
    return HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
