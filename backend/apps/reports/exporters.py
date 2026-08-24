"""Render a :class:`~apps.reports.services.Report` as an Excel or PDF download."""

from datetime import date, datetime
from decimal import Decimal
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

EXCEL_CONTENT_TYPE = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
PDF_CONTENT_TYPE = 'application/pdf'


def format_value(value):
    if isinstance(value, datetime):
        return value.strftime('%d/%m/%Y %H:%M')
    if isinstance(value, date):
        return value.strftime('%d/%m/%Y')
    if isinstance(value, Decimal):
        return f'{value:.2f}'
    return '' if value is None else str(value)


def to_excel(report):
    workbook = Workbook()
    sheet = workbook.active
    sheet.title = 'Reporte'

    sheet.append([report.title])
    sheet['A1'].font = Font(bold=True, size=14)
    sheet.append([])

    sheet.append(report.headers)
    for cell in sheet[3]:
        cell.font = Font(bold=True)

    for row in report.as_table():
        sheet.append([value if isinstance(value, (int, Decimal, date)) else format_value(value) for value in row])

    if report.totals:
        sheet.append([])
        for key, value in report.totals.items():
            sheet.append([key, format_value(value)])

    for index, header in enumerate(report.headers, start=1):
        sheet.column_dimensions[sheet.cell(row=3, column=index).column_letter].width = max(
            len(header) + 4, 16
        )

    buffer = BytesIO()
    workbook.save(buffer)
    return buffer.getvalue()


def to_pdf(report):
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=landscape(A4),
        title=report.title,
        author='Winnie The Gym',
    )
    styles = getSampleStyleSheet()
    story = [Paragraph(report.title, styles['Title']), Spacer(1, 12)]

    data = [report.headers] + [[format_value(value) for value in row] for row in report.as_table()]
    if len(data) == 1:
        data.append(['Sin datos para los filtros seleccionados'] + [''] * (len(report.headers) - 1))

    table = Table(data, repeatRows=1)
    table.setStyle(
        TableStyle(
            [
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f2937')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.25, colors.HexColor('#9ca3af')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')]),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ]
        )
    )
    story.append(table)

    if report.totals:
        totals = ' · '.join(f'{key}: {format_value(value)}' for key, value in report.totals.items())
        story.extend([Spacer(1, 12), Paragraph(f'<b>Totales</b> — {totals}', styles['Normal'])])

    document.build(story)
    return buffer.getvalue()
