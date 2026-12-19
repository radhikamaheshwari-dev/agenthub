
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST


@login_required
@require_POST
def switch_admin_company(request):
    company_id = request.POST.get("company_id")

    company = request.user.companies.filter(
        pk=company_id,
        is_active=True,
    ).first()

    if company is None:
        messages.error(request, "You do not have access to that company.")
    else:
        request.user.current_company = company
        request.user.save(update_fields=["current_company"])

        messages.success(request, f"Switched to {company.name}.")

    redirect_url = request.POST.get("next", "")

    if not url_has_allowed_host_and_scheme(
        url=redirect_url,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        redirect_url = reverse("admin:index")

    return redirect(redirect_url)
