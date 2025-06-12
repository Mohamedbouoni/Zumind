import logging

from django.db import models

logger = logging.getLogger(__name__)

class UserSetting(models.Model):
    """Stores user-specific settings and preferences"""
    key = models.CharField(max_length=255, primary_key=True)
    value = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table= "botserver_user_setting"
        verbose_name = "User Setting"
        verbose_name_plural = "User Settings"
        ordering = ['key']

    def __str__(self):
        return f"{self.key} = {self.value}"