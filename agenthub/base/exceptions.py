from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return None

    error_data = response.data

    if isinstance(error_data, dict):
        message = error_data.get("detail", "Request failed.")
    else:
        message = "Request failed."

    response.data = {
        "success": False,
        "message": str(message),
        "errors": error_data,
    }

    return response