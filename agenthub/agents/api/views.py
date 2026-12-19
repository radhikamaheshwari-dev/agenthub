from django.http import JsonResponse


def agent_list(request):
    return JsonResponse({
        "success": True,
        "message": "Agents API is working"
    })