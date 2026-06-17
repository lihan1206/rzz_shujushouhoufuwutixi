from datetime import datetime
from app.extensions import db


class Submission(db.Model):
    __tablename__ = 'submissions'

    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    submit_time = db.Column(db.DateTime, default=datetime.utcnow)
    # window / mail / online
    channel = db.Column(db.String(32), default='online')
    receipt_no = db.Column(db.String(128), default='')
    # pending / accepted / reviewing / granted / rejected
    status = db.Column(db.String(32), default='pending')
    remark = db.Column(db.Text, default='')
    updated_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    updater = db.relationship('User', foreign_keys=[updated_by])

    def to_dict(self):
        return {
            'id': self.id,
            'project_id': self.project_id,
            'submit_time': self.submit_time.isoformat() if self.submit_time else None,
            'channel': self.channel,
            'receipt_no': self.receipt_no,
            'status': self.status,
            'remark': self.remark,
            'updated_by': self.updated_by,
            'updater_name': self.updater.real_name if self.updater else '',
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
        }
