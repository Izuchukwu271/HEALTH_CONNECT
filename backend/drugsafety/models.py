import uuid
from django.conf import settings
from django.db import models


class RecallNotice(models.Model):
    class Status(models.TextChoices):
        PENDING_VERIFICATION = "PENDING_VERIFICATION", "En attente de vérification"
        ACTIVE = "ACTIVE", "Vérifié et actif"
        CLOSED = "CLOSED", "Clôturé"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    reference_number = models.CharField(max_length=100, unique=True)
    source_authority = models.CharField(max_length=255)
    is_source_verified = models.BooleanField(default=False)
    reason = models.TextField()
    issued_at = models.DateTimeField()
    status = models.CharField(
        max_length=30,
        choices=Status.choices,
        default=Status.PENDING_VERIFICATION,
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="drug_safety_recalls",
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "drug_safety_recall_notice"
        ordering = ["-issued_at"]

    def __str__(self):
        return f"{self.reference_number} - {self.status}"


class RecalledBatch(models.Model):
    class RiskLevel(models.TextChoices):
        HIGH = "HIGH", "Élevé"
        MEDIUM = "MEDIUM", "Moyen"
        LOW = "LOW", "Faible"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recall_notice = models.ForeignKey(
        RecallNotice,
        on_delete=models.CASCADE,
        related_name="recalled_batches",
    )
    # Identifiant provisoire en attendant l'intégration du modèle DrugBatch du module Inventory
    drug_batch_id = models.UUIDField()
    batch_number = models.CharField(max_length=100)
    risk_level = models.CharField(
        max_length=20,
        choices=RiskLevel.choices,
        default=RiskLevel.HIGH,
    )

    class Meta:
        db_table = "drug_safety_recalled_batch"
        constraints = [
            models.UniqueConstraint(
                fields=["recall_notice", "drug_batch_id"],
                name="uq_recall_notice_drug_batch",
            )
        ]

    def __str__(self):
        return f"{self.batch_number} ({self.risk_level})"


class RecallFacilityAction(models.Model):
    class AcknowledgementStatus(models.TextChoices):
        PENDING = "PENDING", "En attente"
        ACKNOWLEDGED = "ACKNOWLEDGED", "Accusé de réception"
        QUARANTINED = "QUARANTINED", "Mis en quarantaine"
        DISPOSED = "DISPOSED", "Éliminé / Retourné"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recall_notice = models.ForeignKey(
        RecallNotice,
        on_delete=models.CASCADE,
        related_name="facility_actions",
    )
    # Identifiant provisoire en attendant l'intégration du modèle Facility
    facility_id = models.UUIDField()
    affected_quantity = models.DecimalField(max_digits=12, decimal_places=2)
    quarantined_quantity = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    disposed_quantity = models.DecimalField(
        max_digits=12, decimal_places=2, default=0
    )
    acknowledgement_status = models.CharField(
        max_length=25,
        choices=AcknowledgementStatus.choices,
        default=AcknowledgementStatus.PENDING,
    )
    final_disposition = models.CharField(max_length=255, blank=True, default="")
    acknowledged_at = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "drug_safety_facility_action"
        constraints = [
            models.UniqueConstraint(
                fields=["recall_notice", "facility_id"],
                name="uq_recall_notice_facility",
            )
        ]

    def __str__(self):
        return f"Action {self.id} - {self.acknowledgement_status}"