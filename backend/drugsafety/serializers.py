from rest_framework import serializers
from .models import RecallFacilityAction, RecallNotice, RecalledBatch


class RecalledBatchSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecalledBatch
        fields = ["id", "drug_batch_id", "batch_number", "risk_level"]
        read_only_fields = ["id"]


class RecallNoticeSerializer(serializers.ModelSerializer):
    recalled_batches = RecalledBatchSerializer(many=True, required=False)

    class Meta:
        model = RecallNotice
        fields = [
            "id",
            "reference_number",
            "source_authority",
            "is_source_verified",
            "reason",
            "issued_at",
            "status",
            "recalled_batches",
            "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def validate(self, attrs):
        status = attrs.get(
            "status",
            self.instance.status if self.instance else RecallNotice.Status.PENDING_VERIFICATION,
        )
        is_verified = attrs.get(
            "is_source_verified",
            self.instance.is_source_verified if self.instance else False,
        )

        if status == RecallNotice.Status.ACTIVE and not is_verified:
            raise serializers.ValidationError(
                {
                    "status": "Un avis de rappel ne peut pas être actif tant que la source n'est pas vérifiée (FR-SAF-02)."
                }
            )
        return attrs

    def create(self, validated_data):
        batches_data = validated_data.pop("recalled_batches", [])
        request = self.context.get("request")
        if request and request.user and request.user.is_authenticated:
            validated_data["created_by"] = request.user

        recall_notice = RecallNotice.objects.create(**validated_data)
        for batch_data in batches_data:
            RecalledBatch.objects.create(recall_notice=recall_notice, **batch_data)
        return recall_notice


class RecallFacilityActionSerializer(serializers.ModelSerializer):
    class Meta:
        model = RecallFacilityAction
        fields = [
            "id",
            "recall_notice",
            "facility_id",
            "affected_quantity",
            "quarantined_quantity",
            "disposed_quantity",
            "acknowledgement_status",
            "final_disposition",
            "acknowledged_at",
            "updated_at",
        ]
        read_only_fields = ["id", "recall_notice", "facility_id", "affected_quantity", "updated_at"]

    def validate(self, attrs):
        affected = self.instance.affected_quantity if self.instance else attrs.get("affected_quantity", 0)
        quarantined = attrs.get(
            "quarantined_quantity",
            self.instance.quarantined_quantity if self.instance else 0,
        )
        disposed = attrs.get(
            "disposed_quantity",
            self.instance.disposed_quantity if self.instance else 0,
        )

        if quarantined < 0 or disposed < 0:
            raise serializers.ValidationError("Les quantités ne peuvent pas être négatives.")
        if (quarantined + disposed) > affected:
            raise serializers.ValidationError(
                "La somme des quantités en quarantaine et éliminées ne peut pas dépasser la quantité affectée."
            )
        return attrs