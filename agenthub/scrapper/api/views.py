from django.http import JsonResponse


def scrapper_list(request):
    return JsonResponse({
        "success": True,
        "message": "Scrapper API is working"
    })