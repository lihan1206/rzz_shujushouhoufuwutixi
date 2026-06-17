from datetime import datetime
from app.extensions import db


class AuditRecord(db.Model):
    __tablename__ = 'audit_records'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    # pending / approved / needs_supplement
    status = db.Column(db.String(32), nullable=False, default='pending')
    comment = db.Column(db.Text, default='')
    auditor_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    audited_at = db.Column(db.DateTime, default=datetime.utcnow)

    auditor = db.relationship('User', foreign_keys=[auditor_id])

    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'status': self.status,
            'comment': self.comment,
            'auditor_id': self.auditor_id,
            'auditor_name': self.auditor.real_name if self.auditor else '',
            'audited_at': self.audited_at.isoformat() if self.audited_at else None,
        }
