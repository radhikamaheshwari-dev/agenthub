from django.http import JsonResponse


def auth_list(request):
    return JsonResponse({
        "success": True,
        "message": "Auth API is working"
    })