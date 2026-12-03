from rest_framework import mixins, viewsets
from django.db import transaction
from rest_framework.exceptions import ValidationError
from datetime import date, timedelta
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import F, Sum
from django.utils import timezone
from .models import StockAlert
from io import BytesIO
from django.http import HttpResponse

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)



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
    
    
    @action(detail=False, methods=["get"])
    def report(self, request):
        today = date.today()

        records = list(
            self.get_queryset().order_by("batch__medicine__name")
        )

        buffer = BytesIO()

        document = SimpleDocTemplate(
            buffer,
            pagesize=landscape(A4),
            rightMargin=12 * mm,
            leftMargin=12 * mm,
            topMargin=12 * mm,
            bottomMargin=15 * mm,
        )

        styles = getSampleStyleSheet()
        elements = []

        # ------------------------------------------------
        # 1. REPORT HEADER
        # ------------------------------------------------

        elements.append(
            Paragraph(
                "HEALTH CONNECT",
                styles["Title"]
            )
        )

        elements.append(
            Paragraph(
                "DRUG INVENTORY MANAGEMENT REPORT",
                styles["Heading2"]
            )
        )

        elements.append(
            Paragraph(
                f"Generated on: {today.strftime('%d %B %Y')}",
                styles["Normal"]
            )
        )

        elements.append(Spacer(1, 12))

        # ------------------------------------------------
        # 2. CALCULATE INVENTORY STATISTICS
        # ------------------------------------------------

        total_records = len(records)

        total_stock_units = sum(
            record.quantity for record in records
        )

        usable_stock_units = sum(
            record.quantity
            for record in records
            if record.batch.expiry_date >= today
        )

        expired_stock_units = sum(
            record.quantity
            for record in records
            if record.batch.expiry_date < today
        )

        expired_batches = MedicineBatch.objects.filter(
            expiry_date__lt=today
        ).count()

        expiring_soon_batches = MedicineBatch.objects.filter(
            expiry_date__gte=today,
            expiry_date__lte=today + timedelta(days=30)
        ).count()

        low_stock_records = StockRecord.objects.filter(
            quantity__gt=0,
            quantity__lte=F("minimum_stock_level"),
        ).exclude(
            batch__expiry_date__lt=today
        ).count()

        out_of_stock_records = StockRecord.objects.filter(
            quantity=0
        ).count()

        # ------------------------------------------------
        # 3. INVENTORY SUMMARY TABLE
        # ------------------------------------------------

        summary_data = [
            ["INVENTORY METRIC", "VALUE"],
            ["Total stock records", str(total_records)],
            ["Total physical stock units", str(total_stock_units)],
            ["Usable stock units", str(usable_stock_units)],
            ["Expired stock units", str(expired_stock_units)],
            ["Expired medicine batches", str(expired_batches)],
            ["Batches expiring within 30 days", str(expiring_soon_batches)],
            ["Low-stock records", str(low_stock_records)],
            ["Out-of-stock records", str(out_of_stock_records)],
        ]

        summary_table = Table(
            summary_data,
            colWidths=[100 * mm, 40 * mm],
        )

        summary_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B5E")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F0F4F8")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))

        elements.append(
            Paragraph("INVENTORY OVERVIEW", styles["Heading2"])
        )

        elements.append(summary_table)
        elements.append(Spacer(1, 18))

        # ------------------------------------------------
        # 4. DETAILED INVENTORY TABLE
        # ------------------------------------------------

        elements.append(
            Paragraph("DETAILED STOCK RECORDS", styles["Heading2"])
        )

        data = [[
            "Medicine",
            "Batch Number",
            "Expiry Date",
            "Quantity",
            "Minimum",
            "Facility ID",
            "Status",
        ]]

        # Create a smaller text style for table cells.
        cell_style = styles["Normal"]
        cell_style.fontSize = 7
        cell_style.leading = 9

        for record in records:

            if record.batch.expiry_date < today:
                status = "EXPIRED"

            elif record.quantity == 0:
                status = "OUT OF STOCK"

            elif record.quantity <= record.minimum_stock_level:
                status = "LOW STOCK"

            else:
                status = "AVAILABLE"

            facility_text = str(record.facility_id)

            # Allow long UUID values to wrap inside the cell.
            facility_paragraph = Paragraph(
                facility_text,
                cell_style
            )

            data.append([
                Paragraph(record.batch.medicine.name, cell_style),
                Paragraph(record.batch.batch_number, cell_style),
                record.batch.expiry_date.strftime("%d-%m-%Y"),
                str(record.quantity),
                str(record.minimum_stock_level),
                facility_paragraph,
                status,
            ])

        inventory_table = Table(
            data,
            repeatRows=1,
            colWidths=[
                38 * mm,
                32 * mm,
                27 * mm,
                17 * mm,
                17 * mm,
                65 * mm,
                30 * mm,
            ],
        )

        inventory_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B5E")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
                colors.white,
                colors.HexColor("#EAF0F7"),
            ]),
            ("LEFTPADDING", (0, 0), (-1, -1), 6),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 8),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ]))

        elements.append(inventory_table)

        # ------------------------------------------------
        # 5. REPORT FOOTER
        # ------------------------------------------------

        elements.append(Spacer(1, 18))

        elements.append(
            Paragraph(
                "HEALTH CONNECT - Integrated Public Health ERP System",
                styles["Italic"]
            )
        )

        document.build(elements)

        buffer.seek(0)

        response = HttpResponse(
            buffer.getvalue(),
            content_type="application/pdf"
        )

        response["Content-Disposition"] = (
            'attachment; filename="health_connect_inventory_report.pdf"'
        )

        return response


    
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
