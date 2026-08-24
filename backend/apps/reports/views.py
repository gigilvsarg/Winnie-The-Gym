from django.http import HttpResponse
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.users.permissions import IsGymAdmin

from .exporters import EXCEL_CONTENT_TYPE, PDF_CONTENT_TYPE, to_excel, to_pdf
from .serializers import ReportFilterSerializer
from .services import attendance_report, billing_report, overdue_report


class ReportView(APIView):
    """Generates and exports the backoffice reports (/admin/reportes)."""

    permission_classes = (IsGymAdmin,)

    def get(self, request):
        filters = ReportFilterSerializer(data=request.query_params)
        filters.is_valid(raise_exception=True)
        data = filters.validated_data

        report = self._build(data)
        export = data['export']

        if export == 'excel':
            return self._download(
                to_excel(report), EXCEL_CONTENT_TYPE, f'{data["type"]}.xlsx'
            )
        if export == 'pdf':
            return self._download(to_pdf(report), PDF_CONTENT_TYPE, f'{data["type"]}.pdf')

        return Response(
            {
                'title': report.title,
                'columns': [{'key': c.key, 'label': c.label} for c in report.columns],
                'rows': report.rows,
                'totals': report.totals,
            }
        )

    def _build(self, data):
        if data['type'] == 'morosidad':
            return overdue_report(as_of=data['date_to'], plan_id=data.get('plan'))
        if data['type'] == 'facturacion':
            return billing_report(data['date_from'], data['date_to'], plan_id=data.get('plan'))
        return attendance_report(
            data['date_from'], data['date_to'], gym_class_id=data.get('gym_class')
        )

    def _download(self, content, content_type, filename):
        response = HttpResponse(content, content_type=content_type)
        response['Content-Disposition'] = f'attachment; filename="{filename}"'
        return response
