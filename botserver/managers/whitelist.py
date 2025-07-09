from django.db import models


class WhitelistManager(models.Manager):
    def is_whitelisted(self, user_id: int) -> bool:
        """
        Check if a user is whitelisted.
        """
        return self.filter(user_id=user_id).exists()

    def add_to_whitelist(self, user_id: int) -> bool:
        """
        Add a user to the whitelist if they're not already whitelisted.
        """
        if not self.is_whitelisted(user_id):
            self.create(user_id=user_id)
            return True
        return False

    def remove_from_whitelist(self, user_id: int) -> bool:
        """
        Remove a user from the whitelist if they exist.
        """
        if self.is_whitelisted(user_id):
            self.filter(user_id=user_id).delete()
            return True
        return False
