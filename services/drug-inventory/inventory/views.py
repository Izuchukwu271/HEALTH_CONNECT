from rest_framework import mixins, viewsets
from django.db import transaction
from rest_framework.exceptions import ValidationError
from datetime import date, timedelta
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import F, Sum
from django.utils import timezone
from .models import StockAlert



from .models import (
    Medicine,
    MedicineBatch,
    StockRecord,
    StockTransaction,
)

from .serializers import (
    MedicineSerializer,
    MedicineBatchSerializer,
    StockRecordSerializer,
    StockTransactionSerializer,
    StockAlertSerializer,
)


class MedicineViewSet(viewsets.ModelViewSet):
    queryset = Medicine.objects.all()
    serializer_class = MedicineSerializer


class MedicineBatchViewSet(viewsets.ModelViewSet):
    queryset = MedicineBatch.objects.select_related("medicine")
    serializer_class = MedicineBatchSerializer

    @action(detail=False, methods=["get"])
    def expired(self, request):
        batches = self.get_queryset().filter(
            expiry_date__lt=date.today()
        )
        serializer = self.get_serializer(batches, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def critical(self, request):
        today = date.today()
        batches = self.get_queryset().filter(
            expiry_date__gte=today,
            expiry_date__lte=today + timedelta(days=30)
        )
        serializer = self.get_serializer(batches, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def warning(self, request):
        today = date.today()
        batches = self.get_queryset().filter(
            expiry_date__gt=today + timedelta(days=30),
            expiry_date__lte=today + timedelta(days=60)
        )
        serializer = self.get_serializer(batches, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def valid(self, request):
        batches = self.get_queryset().filter(
            expiry_date__gt=date.today() + timedelta(days=60)
        )
        serializer = self.get_serializer(batches, many=True)
        return Response(serializer.data)

class StockRecordViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockRecord.objects.select_related(
        "batch",
        "batch__medicine",
    )
    serializer_class = StockRecordSerializer

    @action(detail=False, methods=["get"])
    def low_stock(self, request):
        records = self.get_queryset().filter(
            quantity__gt=0,
            quantity__lte=F("minimum_stock_level"),
        )

        serializer = self.get_serializer(records, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def out_of_stock(self, request):
        records = self.get_queryset().filter(quantity=0)

        serializer = self.get_serializer(records, many=True)
        return Response(serializer.data)
    
    @action(detail=False, methods=["get"])
    def dashboard(self, request):
        today = date.today()

        # Count all registered medicines.
        total_medicines = Medicine.objects.count()

        # Count all medicine batches.
        total_batches = MedicineBatch.objects.count()

        # Count all stock records.
        total_stock_records = StockRecord.objects.count()

        # Calculate the total quantity of medicine in stock.
        total_stock_units = (
            StockRecord.objects.aggregate(
                total=Sum("quantity")
            )["total"] or 0
        )

        # Find records with low stock.
        low_stock_records = StockRecord.objects.filter(
            quantity__gt=0,
            quantity__lte=F("minimum_stock_level")
        ).count()

        # Find records with no stock.
        out_of_stock_records = StockRecord.objects.filter(
            quantity=0
        ).count()

        # Count expired batches.
        expired_batches = MedicineBatch.objects.filter(
            expiry_date__lt=today
        ).count()

        # Count batches expiring within 30 days.
        expiring_soon_batches = MedicineBatch.objects.filter(
            expiry_date__gte=today,
            expiry_date__lte=today + timedelta(days=30)
        ).count()

        return Response({
            "total_medicines": total_medicines,
            "total_batches": total_batches,
            "total_stock_records": total_stock_records,
            "total_stock_units": total_stock_units,
            "low_stock_records": low_stock_records,
            "out_of_stock_records": out_of_stock_records,
            "expired_batches": expired_batches,
            "expiring_soon_batches": expiring_soon_batches,
        })

    
class StockTransactionViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    mixins.CreateModelMixin,
    viewsets.GenericViewSet,
):
    queryset = StockTransaction.objects.select_related(
        "stock_record",
        "stock_record__batch",
        "stock_record__batch__medicine",
    )
    serializer_class = StockTransactionSerializer
    def update_stock_alert(self, stock_record):
        if stock_record.quantity == 0:
            alert_type = StockAlert.AlertType.OUT_OF_STOCK

        elif stock_record.quantity <= stock_record.minimum_stock_level:
            alert_type = StockAlert.AlertType.LOW_STOCK

        else:
            alert_type = None

        active_alerts = StockAlert.objects.filter(
            stock_record=stock_record,
            status=StockAlert.AlertStatus.ACTIVE
        )

        if alert_type is None:
            active_alerts.update(
                status=StockAlert.AlertStatus.RESOLVED,
                resolved_at=timezone.now()
            )
            return

        active_alerts.exclude(
            alert_type=alert_type
        ).update(
            status=StockAlert.AlertStatus.RESOLVED,
            resolved_at=timezone.now()
        )

        if not active_alerts.filter(alert_type=alert_type).exists():
            StockAlert.objects.create(
                stock_record=stock_record,
                alert_type=alert_type
            )

    @transaction.atomic
    def perform_create(self, serializer):
        stock_record_id = serializer.validated_data[
            "stock_record"
        ].pk

        # Lock the stock record while processing this transaction.
        stock_record = StockRecord.objects.select_for_update().get(
            pk=stock_record_id
        )

        transaction_type = serializer.validated_data[
            "transaction_type"
        ]

        quantity = serializer.validated_data["quantity"]

        if transaction_type in [
            StockTransaction.TransactionType.RECEIPT,
            StockTransaction.TransactionType.TRANSFER_IN,
        ]:
            new_quantity = stock_record.quantity + quantity

        elif transaction_type in [
            StockTransaction.TransactionType.ISSUE,
            StockTransaction.TransactionType.TRANSFER_OUT,
        ]:
    # Prevent issuing or transferring expired medicine.
            if stock_record.batch.expiry_date < date.today():
                        raise ValidationError({
                            "batch": "Cannot issue or transfer expired medicine."
                        })

            # Check whether sufficient stock is available.
            if stock_record.quantity < quantity:
                raise ValidationError({
                    "quantity": "Insufficient stock available."
                })

            new_quantity = stock_record.quantity - quantity

        
        else:
            raise ValidationError({
                "transaction_type": (
                    "Stock adjustment is not yet supported."
                )
            })

        # Save the transaction and update stock together.
        serializer.save(stock_record=stock_record)

        stock_record.quantity = new_quantity
        stock_record.save(
            update_fields=["quantity", "last_updated"]
        )
        self.update_stock_alert(stock_record)

class StockAlertViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = StockAlert.objects.select_related(
        "stock_record",
        "stock_record__batch",
        "stock_record__batch__medicine",
    ).order_by("-created_at")

    serializer_class = StockAlertSerializer

    @action(detail=False, methods=["get"])
    def active(self, request):
        alerts = self.get_queryset().filter(status="active")
        serializer = self.get_serializer(alerts, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=["get"])
    def resolved(self, request):
        alerts = self.get_queryset().filter(status="resolved")
        serializer = self.get_serializer(alerts, many=True)
        return Response(serializer.data)        
