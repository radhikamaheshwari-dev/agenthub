from django.db import models
from base.models import CompanyBaseModel


class KnowledgeDocument(CompanyBaseModel):
    title = models.CharField(max_length=255)
    content = models.TextField()
    source = models.CharField(max_length=500, blank=True)

    def __str__(self):
        return self.title