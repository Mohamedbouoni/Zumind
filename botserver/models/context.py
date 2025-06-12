import logging

from django.db import models

logger = logging.getLogger(__name__)

class Context(models.Model):
    """Stores bot contexts/sessions"""
    name = models.CharField(max_length=255, primary_key=True)
    value = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Bot Context"
        verbose_name_plural = "Bot Contexts"
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.name} (updated: {self.updated_at})"