from django.contrib import admin


class CompanyScopedAdmin(admin.ModelAdmin):

    def get_queryset(self, request):
        model = self.model

        # Bypass CompanyManager so we can apply the admin rule ourselves.
        if hasattr(model, "all_objects"):
            queryset = model.all_objects.all()

            # Preserve the normal manager's active-record behaviour.
            if any(field.name == "is_active" for field in model._meta.fields):
                queryset = queryset.filter(is_active=True)
        else:
            queryset = super().get_queryset(request)

        if request.user.is_superuser:
            return queryset

        company = getattr(request.user, "current_company", None)

        if company is None:
            return queryset.none()

        return queryset.filter(company=company)


    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        # Superusers can choose related records from any company.
        if request.user.is_superuser:
            return super().formfield_for_foreignkey(
                db_field, request, **kwargs
            )

        company = getattr(request.user, "current_company", None)

        if company is None:
            kwargs["queryset"] = db_field.remote_field.model.objects.none()

        else:
            related_model = db_field.remote_field.model

            # Filter the dropdown if the related model has a company field.
            if any(field.name == "company" for field in related_model._meta.fields):
                kwargs["queryset"] = related_model.objects.filter(
                    company=company
                )

            # The company dropdown itself should show only the current company.
            elif related_model._meta.label_lower == "company.company":
                kwargs["queryset"] = related_model.objects.filter(
                    pk=company.pk
                )

        return super().formfield_for_foreignkey(
            db_field, request, **kwargs
        )
