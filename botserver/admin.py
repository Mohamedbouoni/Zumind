# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from django.contrib import admin

from botserver.models.context import Context
from botserver.models.deletable_message import DeletableMessage
from botserver.models.user_setting import UserSetting


# Register your models here.
@admin.register(DeletableMessage)
class DeletableMessageAdmin(admin.ModelAdmin):
    list_display = ('id', 'message_type', 'expiry_date', 'is_expired')
    list_filter = ('message_type', 'expiry_date')
    readonly_fields = ('created_at', 'updated_at', 'is_expired')
    fieldsets = (
        (None, {
            'fields': ('content', 'message_type')
        }),
        ('Dates', {
            'fields': ('expiry_date', 'created_at', 'updated_at', 'is_expired')
        }),
    )


@admin.register(Context)
class ContextAdmin(admin.ModelAdmin):
    list_display = ('name', 'value', 'updated_at')
    search_fields = ('name', 'value')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20


@admin.register(UserSetting)
class UserSettingAdmin(admin.ModelAdmin):
    list_display = ('key', 'value', 'updated_at')
    search_fields = ('key', 'value')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20
