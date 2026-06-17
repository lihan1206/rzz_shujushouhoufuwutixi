import os
from flask import Blueprint, request, session, current_app, send_file
from app.models.project import Project
from app.models.material import Material
from app.services.doc_generator import generate_application_form, generate_software_manual, generate_user_guide
from app.services.packager import pack_project_materials
from app.services.report import export_project_report
from app.utils.helpers import ok, fail, login_required, log_operation

documents_bp = Blueprint('documents', __name__)


@documents_bp.route('/generate/<int:pid>', methods=['POST'])
@login_required
def generate_docs(pid):
    proj = Project.query.filter_by(id=pid).filter(Project.deleted_at.is_(None)).first()
    if not proj:
        return fail('项目不存在')

    data = request.get_json() or {}
    doc_type = data.get('doc_type', 'application_form')

    out_dir = os.path.join(current_app.config['GENERATED_FOLDER'], str(pid))
    os.makedirs(out_dir, exist_ok=True)

    try:
        if doc_type == 'application_form':
            path = generate_application_form(proj, out_dir)
        elif doc_type == 'software_manual':
            path = generate_software_manual(proj, out_dir)
        elif doc_type == 'user_guide':
            path = generate_user_guide(proj, out_dir)
        else:
            return fail('文档类型无效')
    except Exception as e:
        return fail(f'文档生成失败：{str(e)}')

    log_operation('生成文档', f'{proj.name} - {doc_type}')
    filename = os.path.basename(path)
    return ok({'filename': filename, 'doc_type': doc_type}, '文档生成成功')


@documents_bp.route('/download/<int:pid>/<filename>', methods=['GET'])
@login_required
def download_doc(pid, filename):
    out_dir = os.path.join(current_app.config['GENERATED_FOLDER'], str(pid))
    file_path = os.path.join(out_dir, filename)
    if not os.path.exists(file_path):
        return fail('文件不存在')
    return send_file(file_path, as_attachment=True, download_name=filename)


@documents_bp.route('/list/<int:pid>', methods=['GET'])
@login_required
def list_generated(pid):
    out_dir = os.path.join(current_app.config['GENERATED_FOLDER'], str(pid))
    if not os.path.exists(out_dir):
        return ok([])

    files = []
    for fname in os.listdir(out_dir):
        fpath = os.path.join(out_dir, fname)
        if os.path.isfile(fpath):
            files.append({
                'filename': fname,
                'size': os.path.getsize(fpath),
                'modified': os.path.getmtime(fpath),
            })
    files.sort(key=lambda x: x['modified'], reverse=True)
    return ok(files)


@documents_bp.route('/pack/<int:pid>', methods=['POST'])
@login_required
def pack_materials(pid):
    proj = Project.query.filter_by(id=pid).filter(Project.deleted_at.is_(None)).first()
    if not proj:
        return fail('项目不存在')

    try:
        zip_path = pack_project_materials(proj, current_app.config)
    except Exception as e:
        return fail(f'打包失败：{str(e)}')

    log_operation('打包材料', proj.name)
    return send_file(zip_path, as_attachment=True,
                     download_name=os.path.basename(zip_path))


@documents_bp.route('/export_report', methods=['GET'])
@login_required
def export_report():
    try:
        path = export_project_report(current_app.config['GENERATED_FOLDER'])
    except Exception as e:
        return fail(f'报表导出失败：{str(e)}')

    log_operation('导出报表', '')
    return send_file(path, as_attachment=True,
                     download_name=os.path.basename(path))
