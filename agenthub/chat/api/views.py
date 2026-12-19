from django.http import JsonResponse


def chat_list(request):
    return JsonResponse({
        "success": True,
        "message": "Chats API is working"
    })