from datetime import datetime
from app.extensions import db


class OperationLog(db.Model):
    __tablename__ = 'operation_logs'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    username = db.Column(db.String(64), default='')
    action = db.Column(db.String(64), nullable=False)
    target = db.Column(db.String(200), default='')
    detail = db.Column(db.Text, default='')
    ip = db.Column(db.String(64), default='')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.username,
            'action': self.action,
            'target': self.target,
            'detail': self.detail,
            'ip': self.ip,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
