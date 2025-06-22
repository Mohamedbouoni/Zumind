# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
from django.db import migrations, models

class Migration(migrations.Migration):

    dependencies = [
        ('botserver', '0003_messagestore'),
    ]

    operations = [
        migrations.RemoveIndex(
            model_name='botconfig',
            name='botserver_b_key_cf28eb_idx',
        ),
        migrations.RenameField(
            model_name='botconfig',
            old_name='context',
            new_name='scope',
        ),
        migrations.AlterField(
            model_name='botconfig',
            name='scope',
            field=models.CharField(blank=True, choices=[('app', 'APP'), ('user', 'USER'), ('topic', 'TOPIC')], help_text='Scope for this config: app, user, topic, etc.', max_length=20, null=True),
        ),
        migrations.AlterField(
            model_name='botconfig',
            name='key',
            field=models.CharField(choices=[('provider', 'PROVIDER'), ('model', 'MODEL')], max_length=100),
        ),
        migrations.AddIndex(
            model_name='botconfig',
            index=models.Index(fields=['key', 'scope'], name='botserver_b_key_f6cc6b_idx'),
        ),
    ]
