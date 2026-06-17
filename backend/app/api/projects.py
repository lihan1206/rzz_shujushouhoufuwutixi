from datetime import datetime
from flask import Blueprint, request, session
from app.extensions import db
from app.models.project import Project
from app.utils.helpers import ok, fail, login_required, log_operation, get_page_args, paginate_query

projects_bp = Blueprint('projects', __name__)


@projects_bp.route('', methods=['GET'])
@login_required
def list_projects():
    page, per_page = get_page_args()
    keyword = request.args.get('keyword', '').strip()
    status = request.args.get('status', '').strip()

    query = Project.query.filter(Project.deleted_at.is_(None))

    if keyword:
        query = query.filter(
            db.or_(
                Project.name.like(f'%{keyword}%'),
                Project.copyright_owner.like(f'%{keyword}%'),
            )
        )
    if status:
        query = query.filter_by(status=status)

    query = query.order_by(Project.created_at.desc())
    result = paginate_query(query, page, per_page)
    return ok(result)


@projects_bp.route('/<int:pid>', methods=['GET'])
@login_required
def get_project(pid):
    proj = Project.query.filter_by(id=pid).filter(Project.deleted_at.is_(None)).first()
    if not proj:
        return fail('项目不存在')
    return ok(proj.to_dict())


@projects_bp.route('', methods=['POST'])
@login_required
def create_project():
    data = request.get_json()
    if not data:
        return fail('请求参数错误')

    required = ['name', 'version', 'copyright_owner', 'dev_end_date', 'category', 'dev_language', 'run_env']
    for field in required:
        if not data.get(field):
            return fail(f'缺少必填字段：{field}')

    proj = Project(
        name=data['name'],
        version=data['version'],
        copyright_owner=data['copyright_owner'],
        dev_end_date=datetime.strptime(data['dev_end_date'], '%Y-%m-%d').date(),
        category=data['category'],
        dev_language=data['dev_language'],
        run_env=data['run_env'],
        brief=data.get('brief', ''),
        func_desc=data.get('func_desc', ''),
        created_by=session['user_id'],
    )

    if data.get('dev_start_date'):
        proj.dev_start_date = datetime.strptime(data['dev_start_date'], '%Y-%m-%d').date()
    if data.get('first_publish_date'):
        proj.first_publish_date = datetime.strptime(data['first_publish_date'], '%Y-%m-%d').date()

    db.session.add(proj)
    db.session.commit()
    log_operation('创建项目', proj.name)

    return ok(proj.to_dict(), '项目创建成功')


@projects_bp.route('/<int:pid>', methods=['PUT'])
@login_required
def update_project(pid):
    proj = Project.query.filter_by(id=pid).filter(Project.deleted_at.is_(None)).first()
    if not proj:
        return fail('项目不存在')

    data = request.get_json()

    updatable = ['name', 'version', 'copyright_owner', 'category', 'dev_language',
                 'run_env', 'brief', 'func_desc', 'status']
    for key in updatable:
        if key in data:
            setattr(proj, key, data[key])

    date_fields = ['dev_start_date', 'dev_end_date', 'first_publish_date']
    for df in date_fields:
        if df in data and data[df]:
            setattr(proj, df, datetime.strptime(data[df], '%Y-%m-%d').date())

    proj.updated_at = datetime.utcnow()
    db.session.commit()
    log_operation('编辑项目', proj.name)

    return ok(proj.to_dict(), '项目更新成功')


@projects_bp.route('/<int:pid>', methods=['DELETE'])
@login_required
def delete_project(pid):
    proj = Project.query.filter_by(id=pid).filter(Project.deleted_at.is_(None)).first()
    if not proj:
        return fail('项目不存在')

    proj.deleted_at = datetime.utcnow()
    db.session.commit()
    log_operation('删除项目', proj.name)

    return ok(msg='项目已删除')
