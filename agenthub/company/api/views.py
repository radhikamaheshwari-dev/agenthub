from django.http import JsonResponse


def company_list(request):
    return JsonResponse({
        "success": True,
        "message": "Company API is working"
    })