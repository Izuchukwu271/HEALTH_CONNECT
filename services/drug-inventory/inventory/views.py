from rest_framework import mixins, viewsets
from django.db import transaction
from rest_framework.exceptions import ValidationError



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
    queryset = MedicineBatch.objects.all()
    serializer_class = MedicineBatchSerializer


class StockRecordViewSet(viewsets.ModelViewSet):
    queryset = StockRecord.objects.all()
    serializer_class = StockRecordSerializer


class StockTransactionViewSet(viewsets.ModelViewSet):
    queryset = StockTransaction.objects.all()
    serializer_class = StockTransactionSerializer
