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


@admin.register(Context)
class ContextAdmin(admin.ModelAdmin):
    list_display = ('name', 'value', 'updated_at')
    search_fields = ('name', 'value')
    readonly_fields = ('created_at', 'updated_at')
    list_per_page = 20
