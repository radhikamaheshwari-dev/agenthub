from rest_framework.permissions import BasePermission
from base.context import set_current_company


class HasCompanyAccess(BasePermission):
    message = "You do not have access to the selected company."

    def has_permission(self, request, view):
        user = request.user

        if not user or not user.is_authenticated:
            return False

        company = user.current_company

        if company is None:
            self.message = "Please select a company first."
            return False
        
        if not company.is_active:
            self.message = "Your selected company is inactive."
            return False

        if not user.companies.filter(pk=company.pk).exists():
            return False

        # Establish company context for this API request.
        token = set_current_company(company)
        request._request._company_context_token = token

        return True