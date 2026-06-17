from datetime import datetime
from flask import Blueprint, request, session
from app.extensions import db
from app.models.user import User
from app.utils.helpers import ok, fail, login_required, log_operation

auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data:
        return fail('请求参数错误')

    username = data.get('username', '').strip()
    password = data.get('password', '')

    if not username or not password:
        return fail('用户名和密码不能为空')

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return fail('用户名或密码错误')

    if user.status != 1:
        return fail('账号已被禁用，请联系管理员')

    session['user_id'] = user.id
    session['username'] = user.username
    session['role'] = user.role
    session.permanent = True

    user.last_login = datetime.utcnow()
    db.session.commit()

    log_operation('登录', user.username)

    return ok(user.to_dict(), '登录成功')


@auth_bp.route('/logout', methods=['POST'])
@login_required
def logout():
    log_operation('登出', session.get('username', ''))
    session.clear()
    return ok(msg='已退出登录')


@auth_bp.route('/info', methods=['GET'])
@login_required
def get_info():
    user = User.query.get(session['user_id'])
    if not user:
        session.clear()
        return fail('用户不存在', 401)
    return ok(user.to_dict())


@auth_bp.route('/password', methods=['PUT'])
@login_required
def change_password():
    data = request.get_json()
    old_pwd = data.get('old_password', '')
    new_pwd = data.get('new_password', '')

    if len(new_pwd) < 8:
        return fail('新密码长度不能少于8位')

    has_letter = any(c.isalpha() for c in new_pwd)
    has_digit = any(c.isdigit() for c in new_pwd)
    if not has_letter or not has_digit:
        return fail('新密码需包含字母和数字')

    user = User.query.get(session['user_id'])
    if not user.check_password(old_pwd):
        return fail('原密码错误')

    user.set_password(new_pwd)
    db.session.commit()
    log_operation('修改密码', user.username)

    return ok(msg='密码修改成功')
