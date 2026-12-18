
from django.core.exceptions import PermissionDenied

from .context import set_current_company, reset_current_company


class CompanyContextMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = None

        if request.user.is_authenticated:
            company = request.user.current_company

            if company is not None:
                # Verify that the selected company belongs to this user.
                if not request.user.companies.filter(
                    pk=company.pk
                ).exists():
                    raise PermissionDenied(
                        "You do not have access to this company."
                    )
                if company.is_active:
                    token = set_current_company(company)

        try:
            response = self.get_response(request)
            return response
        finally:
            permission_token = getattr(
                request, "_company_context_token", None
            )

            if permission_token is not None:
                reset_current_company(permission_token)

            if token is not None:
                reset_current_company(token)
