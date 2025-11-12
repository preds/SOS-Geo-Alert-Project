import csv
import io
import datetime
from django.http import HttpResponse
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm, mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.graphics.shapes import Drawing, Rect
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side

class ExportManager:
    """Gestionnaire centralisé pour les exports avec design professionnel"""
    
    @staticmethod
    def export_csv(headers, data, filename, delimiter=','):
        """Export en CSV"""
        response = HttpResponse(content_type='text/csv; charset=utf-8')
        response['Content-Disposition'] = f'attachment; filename="{filename}.csv"'
        response['Content-Type'] = 'text/csv; charset=utf-8'
        
        # Écrire BOM pour UTF-8 (facultatif mais utile pour Excel)
        response.write('\ufeff')
        
        writer = csv.writer(response, delimiter=delimiter)
        writer.writerow(headers)
        
        for row in data:
            # Nettoyer les données pour CSV
            cleaned_row = []
            for cell in row:
                if cell is None:
                    cleaned_row.append('')
                else:
                    # Échapper les caractères problématiques
                    cleaned_cell = str(cell).replace('"', '""')
                    if ',' in cleaned_cell or '\n' in cleaned_cell or '"' in cleaned_cell:
                        cleaned_cell = f'"{cleaned_cell}"'
                    cleaned_row.append(cleaned_cell)
            writer.writerow(cleaned_row)
        
        return response
    
    @staticmethod
    def export_excel(headers, data, filename, sheet_name='Données'):
        """Export en Excel avec design professionnel"""
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = f'attachment; filename="{filename}.xlsx"'
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = sheet_name[:31]  # Limiter à 31 caractères
        
        # Styles
        header_fill = PatternFill(start_color='366092', end_color='366092', fill_type='solid')
        header_font = Font(color='FFFFFF', bold=True, size=12)
        border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                       top=Side(style='thin'), bottom=Side(style='thin'))
        align_center = Alignment(horizontal='center', vertical='center')
        align_left = Alignment(horizontal='left', vertical='center')
        
        # En-têtes
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=1, column=col, value=header)
            cell.fill = header_fill
            cell.font = header_font
            cell.border = border
            cell.alignment = align_center
        
        # Données
        for row_idx, row_data in enumerate(data, 2):
            for col_idx, value in enumerate(row_data, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                cell.border = border
                cell.alignment = align_left
                
                # Alternance des couleurs de ligne
                if row_idx % 2 == 0:
                    cell.fill = PatternFill(start_color='F2F2F2', end_color='F2F2F2', fill_type='solid')
        
        # Ajuster la largeur des colonnes automatiquement
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50) * 1.2  # Limiter à 50 caractères
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # Geler la première ligne (en-têtes)
        ws.freeze_panes = 'A2'
        
        wb.save(response)
        return response
    
    @staticmethod
    def export_pdf(headers, data, filename, title='Export', model_type=''):
        """Version avancée du PDF avec encore plus de fonctionnalités"""
        response = HttpResponse(content_type='application/pdf')
        response['Content-Disposition'] = f'attachment; filename="{filename}.pdf"'
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4, 
                               topMargin=1.5*cm, 
                               bottomMargin=1.5*cm,
                               leftMargin=1*cm,
                               rightMargin=1*cm)
        
        elements = []
        styles = getSampleStyleSheet()
        
        # Couleurs de la charte graphique
        primary_color = colors.HexColor('#2C5AA0')
        secondary_color = colors.HexColor('#34495E')
        accent_color = colors.HexColor('#E74C3C')
        light_gray = colors.HexColor('#ECF0F1')
        dark_gray = colors.HexColor('#7F8C8D')
        
        # En-tête avec logo (texte pour l'instant)
        header_style = ParagraphStyle(
            'HeaderStyle',
            parent=styles['Heading1'],
            fontSize=18,
            textColor=primary_color,
            alignment=0,
            spaceAfter=5,
            fontName='Helvetica-Bold'
        )
        
        elements.append(Paragraph("SOS GEO ALERT", header_style))
        
        # Ligne de séparation
        elements.append(Spacer(1, 5))
        elements.append(Drawing(500, 1))
        
        # Titre principal
        title_style = ParagraphStyle(
            'MainTitle',
            parent=styles['Heading2'],
            fontSize=14,
            textColor=secondary_color,
            alignment=0,
            spaceAfter=10,
            fontName='Helvetica-Bold'
        )
        
        elements.append(Paragraph(title, title_style))
        
        # Métadonnées
        meta_style = ParagraphStyle(
            'MetaStyle',
            parent=styles['Normal'],
            fontSize=9,
            textColor=dark_gray,
            alignment=0,
            spaceAfter=15
        )
        
        meta_text = f"""
        Type: {model_type.capitalize() if model_type else 'Données'} | 
        Généré le: {datetime.datetime.now().strftime('%d/%m/%Y à %H:%M')} | 
        Total: {len(data)} éléments
        """
        elements.append(Paragraph(meta_text, meta_style))
        
        # Tableau principal
        if data:
            table_data = [headers] + data
            
            # Calculer les largeurs de colonnes proportionnelles
            col_widths = [max(len(str(cell)) for cell in row) for row in zip(*table_data)]
            total_width = sum(col_widths)
            col_widths = [width/total_width * 400 for width in col_widths]
            
            table = Table(table_data, colWidths=col_widths, repeatRows=1)
            
            # Style élégant du tableau
            table.setStyle(TableStyle([
                # En-tête
                ('BACKGROUND', (0, 0), (-1, 0), primary_color),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('TOPPADDING', (0, 0), (-1, 0), 10),
                
                # Données
                ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('TEXTCOLOR', (0, 1), (-1, -1), secondary_color),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                
                # Alternance des couleurs
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_gray]),
                
                # Grille subtile
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#D5DBDB')),
                
                # Surbrillance au survol (simulée)
                ('LINEABOVE', (0, 1), (-1, 1), 0.5, light_gray),
            ]))
            
            elements.append(table)
            elements.append(Spacer(1, 20))
            
            # Résumé en bas de page
            summary_style = ParagraphStyle(
                'SummaryStyle',
                parent=styles['Normal'],
                fontSize=8,
                textColor=dark_gray,
                alignment=2
            )
            
            summary_text = f"Document généré automatiquement • {len(data)} enregistrements"
            elements.append(Paragraph(summary_text, summary_style))
        
        else:
            # Message si pas de données
            empty_style = ParagraphStyle(
                'EmptyStyle',
                parent=styles['Normal'],
                fontSize=12,
                textColor=dark_gray,
                alignment=1,
                backColor=light_gray,
                borderPadding=20
            )
            elements.append(Paragraph("Aucune donnée à exporter", empty_style))
        
        doc.build(elements)
        pdf = buffer.getvalue()
        buffer.close()
        response.write(pdf)
        
        return response

class BaseExporter:
    """Classe de base pour les exportateurs"""
    
    @classmethod
    def get_model(cls):
        """Retourne le modèle associé - À surcharger dans les classes enfants"""
        raise NotImplementedError("Cette méthode doit être implémentée dans la classe enfant")
    
    @classmethod
    def get_headers(cls):
        """Retourne les en-têtes - À surcharger"""
        raise NotImplementedError("Cette méthode doit être implémentée dans la classe enfant")
    
    @classmethod
    def format_data(cls, queryset):
        """Formate les données - À surcharger"""
        raise NotImplementedError("Cette méthode doit être implémentée dans la classe enfant")
    
    @classmethod
    def get_export_data(cls, format_type):
        """Retourne les en-têtes et données formatées"""
        model = cls.get_model()
        queryset = model.objects.all()
        
        headers = cls.get_headers()
        data = cls.format_data(queryset)
        
        return headers, data

class ClientExporter(BaseExporter):
    """Exportateur pour les clients"""
    
    @classmethod
    def get_model(cls):
        from clients.models import Client
        return Client
    
    @classmethod
    def get_headers(cls):
        return ['Nom', 'Prénom', 'Email', 'Téléphone', 'Ville', 'Appareils']
    
    @classmethod
    def format_data(cls, clients):
        data = []
        for client in clients:
            devices = ", ".join([device.name for device in client.devices.all()])
            data.append([
                client.lastname or '-',
                client.firstname or '-',
                client.email or '-',
                client.telephone or '-',
                client.ville or '-',
                devices or 'Aucun',
            ])
        return data

class DeviceExporter(BaseExporter):
    """Exportateur pour les appareils"""
    
    @classmethod
    def get_model(cls):
        from devices.models import Device
        return Device
    
    @classmethod
    def get_headers(cls):
        return ['Nom', 'Device ID', 'Type', 'Statut', 'Assigné à', 'Dernière maintenance']
    
    @classmethod
    def format_data(cls, devices):
        data = []
        for device in devices:
            try:
                # Assignation
                assigned_to = 'Non assigné'
                if device.assigned_to:
                    assigned_to = f"{device.assigned_to.firstname} {device.assigned_to.lastname}"
                
                # Dates
                last_maintenance = device.last_maintenance.strftime('%d/%m/%Y') if device.last_maintenance else '-'
                
                data.append([
                    device.name or '-',
                    device.device_id or '-',
                    device.get_device_type_display(),
                    device.get_status_display(),
                    assigned_to,
                    last_maintenance
                ])
                
            except Exception as e:
                print(f"Erreur lors de l'export de l'appareil {device.id}: {e}")
                continue
                
        return data

# Exporteurs disponibles
EXPORTERS = {
    'clients': ClientExporter,
    'devices': DeviceExporter,
}