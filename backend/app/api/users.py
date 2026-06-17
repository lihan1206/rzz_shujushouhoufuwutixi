from flask import Blueprint, request, session
from app.extensions import db
from app.models.user import User
from app.models.log import OperationLog
from app.utils.helpers import ok, fail, admin_required, login_required, log_operation, get_page_args, paginate_query

users_bp = Blueprint('users', __name__)


@users_bp.route('', methods=['GET'])
@admin_required
def list_users():
    page, per_page = get_page_args()
    keyword = request.args.get('keyword', '').strip()

    query = User.query
    if keyword:
        query = query.filter(
            db.or_(
                User.username.like(f'%{keyword}%'),
                User.real_name.like(f'%{keyword}%'),
            )
        )
    query = query.order_by(User.created_at.desc())
    result = paginate_query(query, page, per_page)
    return ok(result)


@users_bp.route('', methods=['POST'])
@admin_required
def create_user():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')
    real_name = data.get('real_name', '').strip()
    role = data.get('role', 'user')

    if not username or not password:
        return fail('用户名和密码不能为空')

    if len(password) < 8:
        return fail('密码长度不能少于8位')

    if User.query.filter_by(username=username).first():
        return fail('用户名已存在')

    if role not in ('admin', 'user'):
        return fail('角色无效')

    user = User(username=username, real_name=real_name, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    log_operation('创建用户', username)

    return ok(user.to_dict(), '用户创建成功')


@users_bp.route('/<int:uid>', methods=['PUT'])
@admin_required
def update_user(uid):
    user = User.query.get(uid)
    if not user:
        return fail('用户不存在')

    data = request.get_json()

    if 'real_name' in data:
        user.real_name = data['real_name']
    if 'role' in data and data['role'] in ('admin', 'user'):
        user.role = data['role']
    if 'status' in data and data['status'] in (0, 1):
        user.status = data['status']
    if 'password' in data and data['password']:
        if len(data['password']) < 8:
            return fail('密码长度不能少于8位')
        user.set_password(data['password'])

    db.session.commit()
    log_operation('编辑用户', user.username)

    return ok(user.to_dict(), '用户更新成功')


@users_bp.route('/<int:uid>', methods=['DELETE'])
@admin_required
def delete_user(uid):
    user = User.query.get(uid)
    if not user:
        return fail('用户不存在')

    # 不允许删除自己
    if user.id == session.get('user_id'):
        return fail('不能删除当前登录账号')

    username = user.username
    db.session.delete(user)
    db.session.commit()
    log_operation('删除用户', username)

    return ok(msg='用户已删除')


@users_bp.route('/logs', methods=['GET'])
@admin_required
def list_logs():
    page, per_page = get_page_args()
    keyword = request.args.get('keyword', '').strip()
    action = request.args.get('action', '').strip()

    query = OperationLog.query
    if keyword:
        query = query.filter(
            db.or_(
                OperationLog.username.like(f'%{keyword}%'),
                OperationLog.target.like(f'%{keyword}%'),
            )
        )
    if action:
        query = query.filter_by(action=action)

    query = query.order_by(OperationLog.created_at.desc())
    result = paginate_query(query, page, per_page)
    return ok(result)
