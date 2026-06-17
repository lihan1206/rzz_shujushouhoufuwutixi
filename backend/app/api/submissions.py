from flask import Blueprint, request, session
from app.extensions import db
from app.models.submission import Submission
from app.models.project import Project
from app.utils.helpers import ok, fail, login_required, log_operation

submissions_bp = Blueprint('submissions', __name__)


@submissions_bp.route('/project/<int:pid>', methods=['GET'])
@login_required
def list_submissions(pid):
    items = Submission.query.filter_by(project_id=pid).order_by(Submission.submit_time.desc()).all()
    return ok([s.to_dict() for s in items])


@submissions_bp.route('/project/<int:pid>', methods=['POST'])
@login_required
def create_submission(pid):
    proj = Project.query.filter_by(id=pid).filter(Project.deleted_at.is_(None)).first()
    if not proj:
        return fail('项目不存在')

    data = request.get_json()
    channel = data.get('channel', 'online')
    remark = data.get('remark', '')

    if channel not in ('window', 'mail', 'online'):
        return fail('提交渠道无效')

    sub = Submission(
        project_id=pid,
        channel=channel,
        remark=remark,
        updated_by=session['user_id'],
    )
    db.session.add(sub)

    proj.status = 'submitted'
    db.session.commit()
    log_operation('提交申请', f'{proj.name} - {channel}')

    return ok(sub.to_dict(), '提交记录已创建')


@submissions_bp.route('/<int:sid>', methods=['PUT'])
@login_required
def update_submission(sid):
    sub = Submission.query.get(sid)
    if not sub:
        return fail('提交记录不存在')

    data = request.get_json()

    if 'status' in data:
        valid = ('pending', 'accepted', 'reviewing', 'granted', 'rejected')
        if data['status'] not in valid:
            return fail('状态值无效')
        sub.status = data['status']

        # 同步项目状态
        proj = Project.query.get(sub.project_id)
        if proj and data['status'] in ('accepted', 'granted', 'rejected'):
            proj.status = data['status']

    if 'receipt_no' in data:
        sub.receipt_no = data['receipt_no']
    if 'remark' in data:
        sub.remark = data['remark']

    sub.updated_by = session['user_id']
    db.session.commit()
    log_operation('更新提交状态', f'ID:{sid} - {sub.status}')

    return ok(sub.to_dict(), '更新成功')
