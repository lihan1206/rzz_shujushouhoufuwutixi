import os
from datetime import datetime
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from app.extensions import db
from app.models.project import Project


def export_project_report(gen_folder):
    wb = Workbook()
    ws = wb.active
    ws.title = '软著项目统计报表'

    header_font = Font(bold=True, size=12)
    header_fill = PatternFill(start_color='2563EB', end_color='2563EB', fill_type='solid')
    header_font_white = Font(bold=True, size=11, color='FFFFFF')
    thin_border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin'),
    )

    # 标题行
    ws.merge_cells('A1:H1')
    ws['A1'] = '数据售后服务体系系统 - 项目统计报表'
    ws['A1'].font = Font(bold=True, size=16)
    ws['A1'].alignment = Alignment(horizontal='center')

    ws.merge_cells('A2:H2')
    ws['A2'] = f'导出时间：{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
    ws['A2'].alignment = Alignment(horizontal='center')

    headers = ['序号', '软件名称', '版本号', '著作权人', '开发完成日期', '软件类别', '状态', '创建时间']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col, value=header)
        cell.font = header_font_white
        cell.fill = header_fill
        cell.alignment = Alignment(horizontal='center')
        cell.border = thin_border

    status_labels = {
        'draft': '草稿',
        'pending': '待审核',
        'approved': '已通过',
        'submitted': '已提交',
        'accepted': '已受理',
        'reviewing': '审查中',
        'granted': '已授权',
        'rejected': '已驳回',
    }

    projects = Project.query.filter(Project.deleted_at.is_(None)).order_by(Project.created_at.desc()).all()
    for idx, proj in enumerate(projects, 1):
        row = idx + 4
        values = [
            idx,
            proj.name,
            proj.version,
            proj.copyright_owner,
            str(proj.dev_end_date) if proj.dev_end_date else '',
            proj.category,
            status_labels.get(proj.status, proj.status),
            proj.created_at.strftime('%Y-%m-%d') if proj.created_at else '',
        ]
        for col, val in enumerate(values, 1):
            cell = ws.cell(row=row, column=col, value=val)
            cell.border = thin_border
            cell.alignment = Alignment(horizontal='center')

    # 列宽
    widths = [8, 30, 10, 20, 16, 14, 10, 16]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + i)].width = w

    os.makedirs(gen_folder, exist_ok=True)
    date_str = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'项目统计报表_{date_str}.xlsx'
    path = os.path.join(gen_folder, filename)
    wb.save(path)
    return path
