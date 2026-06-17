import os
from datetime import datetime
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def _get_font_path():
    """根据系统查找可用的中文字体"""
    candidates = [
        'C:/Windows/Fonts/simhei.ttf',
        'C:/Windows/Fonts/simsun.ttc',
        'C:/Windows/Fonts/msyh.ttc',
        '/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc',
        '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc',
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return None


def _register_cn_font():
    font_path = _get_font_path()
    if font_path:
        try:
            pdfmetrics.registerFont(TTFont('CNFont', font_path))
            return 'CNFont'
        except Exception:
            pass
    return 'Helvetica'


def generate_application_form(project, out_dir):
    doc = Document()

    style = doc.styles['Normal']
    style.font.size = Pt(12)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run('计算机软件著作权登记申请表')
    run.font.size = Pt(18)
    run.bold = True

    doc.add_paragraph('')

    table = doc.add_table(rows=12, cols=2, style='Table Grid')
    table.autofit = True

    fields = [
        ('软件名称', project.name),
        ('版本号', project.version),
        ('著作权人', project.copyright_owner),
        ('开发完成日期', str(project.dev_end_date) if project.dev_end_date else ''),
        ('首次发表日期', str(project.first_publish_date) if project.first_publish_date else ''),
        ('软件类别', project.category),
        ('开发语言', project.dev_language),
        ('运行环境', project.run_env),
        ('软件简介', project.brief or ''),
        ('功能描述', project.func_desc or ''),
        ('申请日期', datetime.now().strftime('%Y年%m月%d日')),
        ('申请人签章', ''),
    ]

    for i, (label, value) in enumerate(fields):
        table.cell(i, 0).text = label
        table.cell(i, 1).text = value
        for cell in [table.cell(i, 0), table.cell(i, 1)]:
            for paragraph in cell.paragraphs:
                paragraph.style.font.size = Pt(11)

    filename = f'{project.name}_登记申请表.docx'
    path = os.path.join(out_dir, filename)
    doc.save(path)

    # 同时生成PDF版本
    _generate_form_pdf(project, out_dir, fields)

    return path


def _generate_form_pdf(project, out_dir, fields):
    font_name = _register_cn_font()
    filename = f'{project.name}_登记申请表.pdf'
    path = os.path.join(out_dir, filename)

    c = canvas.Canvas(path, pagesize=A4)
    width, height = A4

    c.setFont(font_name, 18)
    c.drawCentredString(width / 2, height - 3 * cm, '计算机软件著作权登记申请表')

    c.setFont(font_name, 11)
    y = height - 5 * cm

    for label, value in fields:
        if y < 3 * cm:
            c.showPage()
            c.setFont(font_name, 11)
            y = height - 3 * cm

        c.drawString(2 * cm, y, f'{label}：{value}')
        y -= 1.2 * cm

    c.save()
    return path


def generate_software_manual(project, out_dir):
    doc = Document()

    style = doc.styles['Normal']
    style.font.size = Pt(12)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(f'{project.name} 软件说明书')
    run.font.size = Pt(18)
    run.bold = True

    doc.add_paragraph('')

    sections = [
        ('一、软件概述', [
            f'{project.name}是一款{project.category}，采用{project.dev_language}语言开发，'
            f'运行于{project.run_env}环境。',
            project.brief or '',
        ]),
        ('二、软件功能', [
            project.func_desc or '请在项目信息中填写详细功能描述。',
        ]),
        ('三、运行环境', [
            f'操作系统：{project.run_env}',
            f'开发语言：{project.dev_language}',
        ]),
        ('四、版本信息', [
            f'版本号：{project.version}',
            f'开发完成日期：{project.dev_end_date}',
            f'著作权人：{project.copyright_owner}',
        ]),
    ]

    for heading, paragraphs in sections:
        h = doc.add_paragraph()
        run = h.add_run(heading)
        run.bold = True
        run.font.size = Pt(14)

        for text in paragraphs:
            if text:
                p = doc.add_paragraph()
                p.add_run(text).font.size = Pt(12)

    filename = f'{project.name}_软件说明书.docx'
    path = os.path.join(out_dir, filename)
    doc.save(path)
    return path


def generate_user_guide(project, out_dir):
    doc = Document()

    style = doc.styles['Normal']
    style.font.size = Pt(12)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title.add_run(f'{project.name} 用户手册')
    run.font.size = Pt(18)
    run.bold = True

    doc.add_paragraph('')

    sections = [
        ('一、产品简介', [
            project.brief or '',
        ]),
        ('二、系统要求', [
            f'运行环境：{project.run_env}',
        ]),
        ('三、安装说明', [
            '请参照部署文档进行软件安装与配置。',
        ]),
        ('四、功能说明', [
            project.func_desc or '请在项目信息中填写详细功能描述。',
        ]),
        ('五、常见问题', [
            '如在使用中遇到问题，请联系技术支持。',
        ]),
    ]

    for heading, paragraphs in sections:
        h = doc.add_paragraph()
        run = h.add_run(heading)
        run.bold = True
        run.font.size = Pt(14)

        for text in paragraphs:
            if text:
                p = doc.add_paragraph()
                p.add_run(text).font.size = Pt(12)

    filename = f'{project.name}_用户手册.docx'
    path = os.path.join(out_dir, filename)
    doc.save(path)
    return path
