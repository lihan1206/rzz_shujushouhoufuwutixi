from datetime import datetime
from app.extensions import db


class Project(db.Model):
    __tablename__ = 'projects'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    version = db.Column(db.String(32), nullable=False)
    copyright_owner = db.Column(db.String(200), nullable=False)
    dev_start_date = db.Column(db.Date)
    dev_end_date = db.Column(db.Date, nullable=False)
    first_publish_date = db.Column(db.Date)
    category = db.Column(db.String(64), nullable=False)
    dev_language = db.Column(db.String(128), nullable=False)
    run_env = db.Column(db.String(200), nullable=False)
    brief = db.Column(db.Text, default='')
    func_desc = db.Column(db.Text, default='')
    # draft/pending/approved/submitted/accepted/granted/rejected
    status = db.Column(db.String(32), default='draft')
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    deleted_at = db.Column(db.DateTime)

    materials = db.relationship('Material', backref='project', lazy='dynamic')
    audits = db.relationship('AuditRecord', backref='project', lazy='dynamic')
    submissions = db.relationship('Submission', backref='project', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'version': self.version,
            'copyright_owner': self.copyright_owner,
            'dev_start_date': self.dev_start_date.isoformat() if self.dev_start_date else None,
            'dev_end_date': self.dev_end_date.isoformat() if self.dev_end_date else None,
            'first_publish_date': self.first_publish_date.isoformat() if self.first_publish_date else None,
            'category': self.category,
            'dev_language': self.dev_language,
            'run_env': self.run_env,
            'brief': self.brief,
            'func_desc': self.func_desc,
            'status': self.status,
            'created_by': self.created_by,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'material_count': self.materials.filter_by().count() if self.materials else 0,
        }
