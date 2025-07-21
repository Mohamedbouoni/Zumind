# ===============================================================
#  Created by:   RIADVICE SUARL
#  Author:       Ghazi Triki
#  Contact:      devops@riadvice.tn
#  Copyright:    2025 RIADVICE SUARL (c)
#  All rights reserved. You may not use, distribute, or modify
#  this code in source or binary form without the express
#  written permission of RIADVICE SUARL.
# ===============================================================
# models.py
from django.db import models
from pgvector.django import VectorField
import hashlib
import uuid


class AIDocument(models.Model):
    class SourceTypes(models.TextChoices):
        WEB = 'web', 'Web Page'
        PDF = 'pdf', 'PDF File'
        DOCX = 'docx', 'Word Document'

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    # Content
    raw_text = models.TextField()
    clean_text = models.TextField(blank=True)
    text_hash = models.BinaryField(max_length=32)  # SHA-256

    # Embeddings
    embedding = VectorField(dimensions=1536)
    embedding_model = models.CharField(max_length=64)
    embedding_time = models.DateTimeField(null=True)

    # Metadata
    source_type = models.CharField(max_length=32, choices=SourceTypes.choices)
    source_id = models.CharField(max_length=256)
    document_date = models.DateTimeField(null=True)

    # Processing
    chunk_index = models.IntegerField(null=True)
    chunk_count = models.IntegerField(null=True)
    language = models.CharField(max_length=8)

    # AI Data
    topics = models.JSONField(default=dict)
    entities = models.JSONField(default=dict)
    summary = models.TextField(blank=True)

    # System
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    processed = models.BooleanField(default=False)

    class Meta:
        managed = False
        db_table = 'ai_documents'  # Explicit table name mapping
        indexes = [
            models.Index(fields=['source_type', 'source_id']),
            models.Index(fields=['processed'], condition=models.Q(processed=False)),
        ]

    def save(self, *args, **kwargs):
        if not self.text_hash:
            self.text_hash = hashlib.sha256(self.raw_text.encode()).digest()
        super().save(*args, **kwargs)
