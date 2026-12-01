from rest_framework import mixins, viewsets
from django.db import transaction
from rest_framework.exceptions import ValidationError
from datetime import date, timedelta
from rest_framework.decorators import action
from rest_framework.response import Response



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

class StockRecordViewSet(
    mixins.ListModelMixin,
    mixins.RetrieveModelMixin,
    viewsets.GenericViewSet,
):
    queryset = StockRecord.objects.all()
    serializer_class = StockRecordSerializer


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
