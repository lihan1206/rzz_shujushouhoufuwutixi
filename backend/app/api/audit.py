from flask import Blueprint, request, session
from app.extensions import db
from app.models.audit import AuditRecord
from app.models.project import Project
from app.utils.helpers import ok, fail, login_required, admin_required, log_operation, get_page_args, paginate_query

audit_bp = Blueprint('audit', __name__)


@audit_bp.route('/project/<int:pid>', methods=['GET'])
@login_required
def list_audits(pid):
    records = AuditRecord.query.filter_by(project_id=pid).order_by(AuditRecord.audited_at.desc()).all()
    return ok([r.to_dict() for r in records])


@audit_bp.route('/project/<int:pid>', methods=['POST'])
@admin_required
def create_audit(pid):
    proj = Project.query.filter_by(id=pid).filter(Project.deleted_at.is_(None)).first()
    if not proj:
        return fail('项目不存在')

    data = request.get_json()
    status = data.get('status', 'pending')
    comment = data.get('comment', '')

    if status not in ('pending', 'approved', 'needs_supplement'):
        return fail('审核状态无效')

    record = AuditRecord(
        project_id=pid,
        status=status,
        comment=comment,
        auditor_id=session['user_id'],
    )
    db.session.add(record)

    # 同步更新项目状态
    status_map = {
        'approved': 'approved',
        'needs_supplement': 'draft',
        'pending': 'pending',
    }
    proj.status = status_map.get(status, proj.status)
    db.session.commit()

    log_operation('审核项目', f'{proj.name} - {status}', comment)

    return ok(record.to_dict(), '审核完成')


@audit_bp.route('/pending', methods=['GET'])
@admin_required
def list_pending():
    page, per_page = get_page_args()
    query = Project.query.filter(
        Project.deleted_at.is_(None),
        Project.status.in_(['pending'])
    ).order_by(Project.updated_at.desc())

    result = paginate_query(query, page, per_page)
    return ok(result)
