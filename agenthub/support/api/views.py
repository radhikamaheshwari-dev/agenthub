from django.http import JsonResponse


def support_list(request):
    return JsonResponse({
        "success": True,
        "message": "Support API is working"
    })