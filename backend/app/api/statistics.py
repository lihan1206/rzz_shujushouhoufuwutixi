from datetime import datetime, timedelta
from flask import Blueprint, request
from sqlalchemy import func, extract
from app.extensions import db
from app.models.project import Project
from app.models.submission import Submission
from app.utils.helpers import ok, login_required

statistics_bp = Blueprint('statistics', __name__)


@statistics_bp.route('/overview', methods=['GET'])
@login_required
def overview():
    total = Project.query.filter(Project.deleted_at.is_(None)).count()
    draft_count = Project.query.filter_by(status='draft').filter(Project.deleted_at.is_(None)).count()
    pending_count = Project.query.filter_by(status='pending').filter(Project.deleted_at.is_(None)).count()
    approved_count = Project.query.filter_by(status='approved').filter(Project.deleted_at.is_(None)).count()
    granted_count = Project.query.filter_by(status='granted').filter(Project.deleted_at.is_(None)).count()
    submitted_count = Project.query.filter(
        Project.status.in_(['submitted', 'accepted', 'reviewing']),
        Project.deleted_at.is_(None)
    ).count()

    return ok({
        'total': total,
        'draft': draft_count,
        'pending': pending_count,
        'approved': approved_count,
        'submitted': submitted_count,
        'granted': granted_count,
    })


@statistics_bp.route('/status_distribution', methods=['GET'])
@login_required
def status_distribution():
    rows = db.session.query(
        Project.status, func.count(Project.id)
    ).filter(
        Project.deleted_at.is_(None)
    ).group_by(Project.status).all()

    data = [{'status': row[0], 'count': row[1]} for row in rows]
    return ok(data)


@statistics_bp.route('/trend', methods=['GET'])
@login_required
def trend():
    """近30天每日新建项目数"""
    since = datetime.utcnow() - timedelta(days=30)
    rows = db.session.query(
        func.date(Project.created_at), func.count(Project.id)
    ).filter(
        Project.created_at >= since,
        Project.deleted_at.is_(None),
    ).group_by(func.date(Project.created_at)).all()

    result = []
    for i in range(30):
        d = (since + timedelta(days=i+1)).strftime('%Y-%m-%d')
        count = 0
        for row in rows:
            if str(row[0]) == d:
                count = row[1]
                break
        result.append({'date': d, 'count': count})

    return ok(result)


@statistics_bp.route('/channel_distribution', methods=['GET'])
@login_required
def channel_distribution():
    rows = db.session.query(
        Submission.channel, func.count(Submission.id)
    ).group_by(Submission.channel).all()

    data = [{'channel': row[0], 'count': row[1]} for row in rows]
    return ok(data)


@statistics_bp.route('/monthly', methods=['GET'])
@login_required
def monthly():
    year = request.args.get('year', datetime.utcnow().year, type=int)
    rows = db.session.query(
        extract('month', Project.created_at), func.count(Project.id)
    ).filter(
        extract('year', Project.created_at) == year,
        Project.deleted_at.is_(None),
    ).group_by(extract('month', Project.created_at)).all()

    data = []
    for m in range(1, 13):
        count = 0
        for row in rows:
            if int(row[0]) == m:
                count = row[1]
                break
        data.append({'month': m, 'count': count})

    return ok(data)
