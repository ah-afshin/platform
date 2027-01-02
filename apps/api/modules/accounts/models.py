import uuid

from django.db import models


class Account(models.Model):
    """Public domain identity. Never an internal Django authentication principal."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    issuer = models.URLField(max_length=500)
    subject = models.CharField(max_length=255)
    email = models.EmailField()
    is_active = models.BooleanField(default=True)
    instructor_eligible = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["issuer", "subject"], name="account_external_identity_unique")
        ]


class Invitation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField()
    digest = models.CharField(max_length=64, unique=True, editable=False)
    expires_at = models.DateTimeField()
    cancelled = models.BooleanField(default=False)
    accepted_at = models.DateTimeField(null=True, editable=False)


class AccountEvent(models.Model):
    actor = models.CharField(max_length=100)
    action = models.CharField(max_length=40)
    object_id = models.UUIDField()
    outcome = models.CharField(max_length=20, default="success")
    occurred_at = models.DateTimeField(auto_now_add=True)
