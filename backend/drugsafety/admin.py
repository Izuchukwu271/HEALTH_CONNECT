from django.contrib import admin
from .models import RecallFacilityAction, RecallNotice, RecalledBatch


class RecalledBatchInline(admin.TabularInline):
    model = RecalledBatch
    extra = 0


@admin.register(RecallNotice)
class RecallNoticeAdmin(admin.ModelAdmin):
    list_display = ("reference_number", "source_authority", "is_source_verified", "status", "issued_at")
    list_filter = ("status", "is_source_verified")
    search_fields = ("reference_number", "source_authority")
    inlines = [RecalledBatchInline]


@admin.register(RecallFacilityAction)
class RecallFacilityActionAdmin(admin.ModelAdmin):
    list_display = ("id", "recall_notice", "facility_id", "affected_quantity", "quarantined_quantity", "acknowledgement_status")
    list_filter = ("acknowledgement_status",)