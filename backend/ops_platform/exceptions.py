"""
AI Ops Platform - 异常处理
AI Ops Platform - Exception Handling

功能描述 / Function Description:
- 自定义异常处理器 / Custom Exception Handler
- 统一API错误响应格式 / Unified API Error Response Format
- 错误日志记录 / Error Logging
- 自定义API异常类 / Custom API Exception Classes

@author AI Ops Team
@version 1.0.0
@license MIT
@copyright 2024 AI Ops Platform
"""

from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    """
    Custom exception handler for consistent error response format.
    """
    # Call REST framework's default exception handler first
    response = exception_handler(exc, context)

    if response is not None:
        # Customize the response format
        custom_response_data = {
            'success': False,
            'error': {
                'code': response.status_code,
                'message': str(exc),
                'details': response.data if hasattr(response, 'data') else None,
            }
        }

        # Log the error
        logger.error(
            f"API Error: {exc.__class__.__name__} - {str(exc)}",
            extra={
                'status_code': response.status_code,
                'path': context.get('request', {}).path if context.get('request') else None,
            }
        )

        response.data = custom_response_data

    else:
        # Handle unhandled exceptions
        logger.exception(f"Unhandled exception: {exc}")

        response = Response(
            {
                'success': False,
                'error': {
                    'code': status.HTTP_500_INTERNAL_SERVER_ERROR,
                    'message': 'An unexpected error occurred.',
                    'details': str(exc) if str(exc) else None,
                }
            },
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    return response


class APIException(Exception):
    """Custom API exception with status code."""

    def __init__(self, message, status_code=status.HTTP_400_BAD_REQUEST):
        self.message = message
        self.status_code = status_code
        super().__init__(message)
