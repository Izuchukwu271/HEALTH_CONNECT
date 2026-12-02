
from rest_framework import serializers
from datetime import date, timedelta
from .models import (
    Medicine,
    MedicineBatch,
    StockRecord,
    StockTransaction,
)
from .models import StockAlert


class MedicineSerializer(serializers.ModelSerializer):
    class Meta:
        model = Medicine
        fields = "__all__"


class MedicineBatchSerializer(serializers.ModelSerializer):
    expiry_status = serializers.SerializerMethodField()
    days_until_expiry = serializers.SerializerMethodField()

    class Meta:
        model = MedicineBatch
        fields = "__all__"

    def validate(self, data):
        manufacturing_date = data.get(
            "manufacturing_date",
            getattr(self.instance, "manufacturing_date", None)
        )

        expiry_date = data.get(
            "expiry_date",
            getattr(self.instance, "expiry_date", None)
        )

        if (
            manufacturing_date
            and expiry_date
            and expiry_date <= manufacturing_date
        ):
            raise serializers.ValidationError({
                "expiry_date": (
                    "Expiry date must be later than manufacturing date."
                )
            })

        return data

    def get_days_until_expiry(self, obj):
        return (obj.expiry_date - date.today()).days

    def get_expiry_status(self, obj):
        days_remaining = self.get_days_until_expiry(obj)

        if days_remaining < 0:
            return "expired"
        elif days_remaining <= 30:
            return "critical"
        elif days_remaining <= 60:
            return "warning"
        else:
            return "valid"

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

class StockAlertSerializer(serializers.ModelSerializer):
    class Meta:
        model = StockAlert
        fields = "__all__"
        read_only_fields = ("created_at", "resolved_at")    
