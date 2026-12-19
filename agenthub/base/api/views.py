from django.http import JsonResponse


def base_list(request):
    return JsonResponse({
        "success": True,
        "message": "Base API is working"
    })