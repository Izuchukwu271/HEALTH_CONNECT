from django.db import models
from django.core.exceptions import ValidationError


class Medicine(models.Model):
    name = models.CharField(max_length=200)
    generic_name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    manufacturer = models.CharField(max_length=200)
    strength = models.CharField(max_length=100)
    dosage_form = models.CharField(max_length=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class MedicineBatch(models.Model):
    medicine = models.ForeignKey(
        Medicine,
        on_delete=models.PROTECT,
        related_name="batches"
    )

    batch_number = models.CharField(max_length=100, unique=True)
    manufacturing_date = models.DateField()
    expiry_date = models.DateField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.medicine.name} - {self.batch_number}"

    def clean(self):
        if (
            self.manufacturing_date
            and self.expiry_date
            and self.expiry_date <= self.manufacturing_date
        ):
            raise ValidationError({
                "expiry_date": (
                    "Expiry date must be later than manufacturing date."
                )
            })

class StockRecord(models.Model):
    batch = models.ForeignKey(
        MedicineBatch,
        on_delete=models.PROTECT,
        related_name="stock_records"
    )

    facility_id = models.UUIDField()
    quantity = models.PositiveIntegerField(default=0)
    minimum_stock_level = models.PositiveIntegerField(default=20)

    last_updated = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.batch.batch_number} - {self.facility_id}"
class StockTransaction(models.Model):

    class TransactionType(models.TextChoices):
        RECEIPT = "receipt", "Stock Received"
        ISSUE = "issue", "Stock Issued"
        TRANSFER_IN = "transfer_in", "Transfer In"
        TRANSFER_OUT = "transfer_out", "Transfer Out"
        ADJUSTMENT = "adjustment", "Stock Adjustment"

    stock_record = models.ForeignKey(
        StockRecord,
        on_delete=models.PROTECT,
        related_name="transactions"
    )

    transaction_type = models.CharField(
        max_length=20,
        choices=TransactionType.choices
    )

    quantity = models.PositiveIntegerField()

    performed_by = models.UUIDField(null=True, blank=True)

    reference = models.CharField(max_length=100, blank=True)

    notes = models.TextField(blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_type} - {self.quantity}"


class StockAlert(models.Model):

    class AlertType(models.TextChoices):
        LOW_STOCK = "low_stock", "Low Stock"
        OUT_OF_STOCK = "out_of_stock", "Out of Stock"

    class AlertStatus(models.TextChoices):
        ACTIVE = "active", "Active"
        RESOLVED = "resolved", "Resolved"

    stock_record = models.ForeignKey(
        StockRecord,
        on_delete=models.PROTECT,
        related_name="alerts"
    )

    alert_type = models.CharField(
        max_length=20,
        choices=AlertType.choices
    )

    status = models.CharField(
        max_length=20,
        choices=AlertStatus.choices,
        default=AlertStatus.ACTIVE
    )

    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.alert_type} - {self.stock_record}"    