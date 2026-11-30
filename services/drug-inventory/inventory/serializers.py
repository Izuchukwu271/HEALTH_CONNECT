
from rest_framework import serializers
from .models import (
    Medicine,
    MedicineBatch,
    StockRecord,
    StockTransaction,
)


class MedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = "__all__"


class MedicineBatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = MedicineBatch
        fields = "__all__"


class StockRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockRecord
        fields = "__all__"



class StockTransactionSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockTransaction
        fields = "__all__"
        read_only_fields = ("created_at",)

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Transaction quantity must be greater than zero."
            )

        return value
