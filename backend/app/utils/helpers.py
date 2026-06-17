import os
import uuid
from datetime import datetime
from functools import wraps
from flask import session, jsonify, request

from app.extensions import db
from app.models.log import OperationLog


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'code': 401, 'msg': '请先登录', 'data': None}), 401
        return f(*args, **kwargs)
    return decorated


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return jsonify({'code': 401, 'msg': '请先登录', 'data': None}), 401
        if session.get('role') != 'admin':
            return jsonify({'code': 403, 'msg': '权限不足', 'data': None}), 403
        return f(*args, **kwargs)
    return decorated


def ok(data=None, msg='success'):
    return jsonify({'code': 200, 'msg': msg, 'data': data})


def fail(msg='操作失败', code=400):
    return jsonify({'code': code, 'msg': msg, 'data': None}), code


def gen_filename(original):
    ext = os.path.splitext(original)[1].lower()
    return f"{uuid.uuid4().hex}{ext}"


def get_page_args():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    if page < 1:
        page = 1
    if per_page < 1 or per_page > 100:
        per_page = 20
    return page, per_page


def log_operation(action, target='', detail=''):
    try:
        entry = OperationLog(
            user_id=session.get('user_id'),
            username=session.get('username', ''),
            action=action,
            target=target,
            detail=detail,
            ip=request.remote_addr or '',
        )
        db.session.add(entry)
        db.session.commit()
    except Exception:
        db.session.rollback()


def paginate_query(query, page, per_page):
    total = query.count()
    items = query.offset((page - 1) * per_page).limit(per_page).all()
    return {
        'items': [item.to_dict() for item in items],
        'total': total,
        'page': page,
        'per_page': per_page,
        'pages': (total + per_page - 1) // per_page,
    }
