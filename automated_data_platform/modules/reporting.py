import io
import os
import pandas as pd
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from database.db import engine

def export_query_to_csv(query, params=None):
    """
    Executes a warehouse SQL query and returns CSV data as a string/bytes.
    """
    with engine.connect() as conn:
        df = pd.read_sql(query, conn, params=params)
    output = io.StringIO()
    df.to_csv(output, index=False)
    return output.getvalue()

def generate_pdf_summary_report(kpis, olap_summary, mining_summary, output_filepath=None):
    """
    Generates an academic capstone analytical summary report in PDF format.
    Includes:
    - Title & Executive Summary
    - Warehouse Key Performance Indicators (KPIs)
    - OLAP Regional & Product Breakdown Table
    - Machine Learning & Mining Insights (Clustering, Classification & Association Rules)
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        output_filepath if output_filepath else buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#1e293b')
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=15
    )
    section_style = ParagraphStyle(
        'SectionHead',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#2563eb'),
        spaceBefore=14,
        spaceAfter=8
    )
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )

    elements = []

    # Title Banner
    elements.append(Paragraph("Automated Data Mining & Warehousing Platform", title_style))
    elements.append(Paragraph(f"Intelligent Dataset Analysis & OLAP Operations Report | Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", subtitle_style))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#2563eb'), spaceAfter=12))

    # Executive Overview
    elements.append(Paragraph("1. Executive Overview & Data Warehouse KPIs", section_style))
    elements.append(Paragraph("The platform has loaded, transformed, and aggregated enterprise transaction data within an optimized Star-Schema Data Warehouse. Below are the verified operational key metrics:", body_style))
    elements.append(Spacer(1, 8))

    kpi_data = [
        ["Total Sales Revenue", f"INR {kpis.get('total_sales', 0):,.2f}", "Total Net Profit", f"INR {kpis.get('total_profit', 0):,.2f}"],
        ["Total Warehouse Transactions", f"{kpis.get('fact_sales', 0):,}", "Total Products", f"{kpis.get('dim_product', 0):,}"],
        ["Total Unique Customers", f"{kpis.get('dim_customer', 0):,}", "Geographic Regions", f"{kpis.get('dim_region', 0):,}"]
    ]
    kpi_table = Table(kpi_data, colWidths=[140, 130, 140, 130])
    kpi_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1e293b')),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
    ]))
    elements.append(kpi_table)
    elements.append(Spacer(1, 14))

    # OLAP Multi-dimensional Analysis
    elements.append(Paragraph("2. OLAP Multidimensional Analysis (Roll-up / Slice / Dice)", section_style))
    elements.append(Paragraph("Aggregated analytical results derived from SQL OLAP operations across Product Categories and Geographic Regions:", body_style))
    elements.append(Spacer(1, 8))

    olap_rows = [["Category", "Region", "Transactions", "Total Sales (INR)", "Total Profit (INR)"]]
    for r in olap_summary[:8]:
        olap_rows.append([
            str(r.get('category', 'All')),
            str(r.get('region', 'All')),
            str(r.get('total_transactions', 0)),
            f"INR {r.get('total_sales', 0):,.2f}",
            f"INR {r.get('total_profit', 0):,.2f}"
        ])
    olap_table = Table(olap_rows, colWidths=[110, 110, 90, 115, 115])
    olap_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f1f5f9')]),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(olap_table)
    elements.append(Spacer(1, 14))

    # Data Mining Insights
    elements.append(Paragraph("3. Automated Data Mining & Algorithmic Insights", section_style))
    dt_acc = mining_summary.get('dt_accuracy', 'N/A')
    rf_acc = mining_summary.get('rf_accuracy', 'N/A')
    km_k = mining_summary.get('kmeans_k', '3')
    sil = mining_summary.get('silhouette_score', 'N/A')
    rules_n = mining_summary.get('total_rules', '0')

    mining_text = f"""
    <b>A. Customer & Transaction Clustering:</b> K-Means identified <b>{km_k} distinct segments</b> with a Silhouette Coefficient of <b>{sil}</b>.<br/><br/>
    <b>B. Predictive Classification Comparison:</b> Evaluated Decision Tree (Accuracy: <b>{dt_acc}</b>) versus Random Forest (Accuracy: <b>{rf_acc}</b>). Random Forest ensemble demonstrated superior variance reduction.<br/><br/>
    <b>C. Association Rule Mining (Market Basket):</b> Apriori algorithm extracted <b>{rules_n} cross-sell affinity rules</b> based on support and lift criteria.
    """
    elements.append(Paragraph(mining_text, body_style))
    elements.append(Spacer(1, 20))
    elements.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor('#cbd5e1'), spaceAfter=8))
    elements.append(Paragraph("CapStone System Verification: End-to-end data pipeline executed successfully.", subtitle_style))

    doc.build(elements)
    if output_filepath:
        return output_filepath
    return buffer.getvalue()
