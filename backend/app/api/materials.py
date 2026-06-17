import os
from flask import Blueprint, request, session, current_app, send_from_directory
from app.extensions import db
from app.models.material import Material
from app.models.project import Project
from app.utils.helpers import ok, fail, login_required, log_operation, gen_filename

materials_bp = Blueprint('materials', __name__)

FILETYPE_MAP = {
    '.zip': 'source',
    '.pdf': 'manual', '.docx': 'manual', '.doc': 'manual',
    '.jpg': 'screenshot', '.jpeg': 'screenshot', '.png': 'screenshot', '.bmp': 'screenshot',
}


@materials_bp.route('/project/<int:pid>', methods=['GET'])
@login_required
def list_materials(pid):
    items = Material.query.filter_by(project_id=pid).order_by(Material.upload_time.desc()).all()
    return ok([m.to_dict() for m in items])


@materials_bp.route('/upload/<int:pid>', methods=['POST'])
@login_required
def upload_material(pid):
    proj = Project.query.filter_by(id=pid).filter(Project.deleted_at.is_(None)).first()
    if not proj:
        return fail('项目不存在')

    if 'file' not in request.files:
        return fail('未选择文件')

    f = request.files['file']
    if not f.filename:
        return fail('文件名为空')

    file_type = request.form.get('file_type', '').strip()
    ext = os.path.splitext(f.filename)[1].lower()

    if not file_type:
        file_type = FILETYPE_MAP.get(ext, 'other')

    stored = gen_filename(f.filename)
    proj_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(pid))
    os.makedirs(proj_dir, exist_ok=True)

    save_path = os.path.join(proj_dir, stored)
    f.save(save_path)
    file_size = os.path.getsize(save_path)

    mat = Material(
        project_id=pid,
        file_type=file_type,
        original_name=f.filename,
        stored_name=stored,
        file_size=file_size,
        uploaded_by=session['user_id'],
    )
    db.session.add(mat)
    db.session.commit()
    log_operation('上传材料', f'{proj.name} - {f.filename}')

    return ok(mat.to_dict(), '上传成功')


@materials_bp.route('/download/<int:mid>', methods=['GET'])
@login_required
def download_material(mid):
    mat = Material.query.get(mid)
    if not mat:
        return fail('文件不存在')

    proj_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(mat.project_id))
    return send_from_directory(proj_dir, mat.stored_name, as_attachment=True,
                               download_name=mat.original_name)


@materials_bp.route('/<int:mid>', methods=['DELETE'])
@login_required
def delete_material(mid):
    mat = Material.query.get(mid)
    if not mat:
        return fail('文件不存在')

    proj_dir = os.path.join(current_app.config['UPLOAD_FOLDER'], str(mat.project_id))
    file_path = os.path.join(proj_dir, mat.stored_name)
    if os.path.exists(file_path):
        os.remove(file_path)

    name = mat.original_name
    db.session.delete(mat)
    db.session.commit()
    log_operation('删除材料', name)

    return ok(msg='文件已删除')


@materials_bp.route('/check/<int:pid>', methods=['GET'])
@login_required
def check_completeness(pid):
    """检查项目材料是否齐全，源码包和说明文档是必须的"""
    materials = Material.query.filter_by(project_id=pid).all()
    type_set = {m.file_type for m in materials}

    missing = []
    if 'source' not in type_set:
        missing.append('源码包(ZIP)')
    if 'manual' not in type_set:
        missing.append('用户手册(PDF/DOCX)')

    complete = len(missing) == 0
    return ok({
        'complete': complete,
        'missing': missing,
        'total_files': len(materials),
        'type_summary': {t: sum(1 for m in materials if m.file_type == t) for t in type_set},
    })
