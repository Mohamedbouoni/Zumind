from django.db import models


class Whitelist(models.Model):
    user_id = models.PositiveIntegerField(unique=True)
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "botserver_whitelist"
        verbose_name = "Whitelisted zulip account"
        verbose_name_plural = "Whitelisted zulip accounts"
        ordering = ['-added_at']

    def __str__(self):
        return f"User ID: {self.user_id}"
