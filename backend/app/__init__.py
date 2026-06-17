import os
from flask import Flask, send_from_directory
from app.config import Config
from app.extensions import db


def create_app():
    dist_dir = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'frontend', 'dist')

    if os.path.isdir(dist_dir):
        flask_app = Flask(__name__, static_folder=dist_dir, static_url_path='')
    else:
        flask_app = Flask(__name__)

    flask_app.config.from_object(Config)

    os.makedirs(flask_app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(flask_app.config['GENERATED_FOLDER'], exist_ok=True)

    db.init_app(flask_app)

    from flask_cors import CORS
    CORS(flask_app, supports_credentials=True, origins='*')

    from app.api.auth import auth_bp
    from app.api.projects import projects_bp
    from app.api.materials import materials_bp
    from app.api.documents import documents_bp
    from app.api.audit import audit_bp
    from app.api.submissions import submissions_bp
    from app.api.statistics import statistics_bp
    from app.api.users import users_bp

    flask_app.register_blueprint(auth_bp, url_prefix='/api/auth')
    flask_app.register_blueprint(projects_bp, url_prefix='/api/projects')
    flask_app.register_blueprint(materials_bp, url_prefix='/api/materials')
    flask_app.register_blueprint(documents_bp, url_prefix='/api/documents')
    flask_app.register_blueprint(audit_bp, url_prefix='/api/audit')
    flask_app.register_blueprint(submissions_bp, url_prefix='/api/submissions')
    flask_app.register_blueprint(statistics_bp, url_prefix='/api/statistics')
    flask_app.register_blueprint(users_bp, url_prefix='/api/users')

    if os.path.isdir(dist_dir):
        @flask_app.route('/')
        def serve_index():
            return send_from_directory(dist_dir, 'index.html')

        @flask_app.errorhandler(404)
        def fallback(e):
            return send_from_directory(dist_dir, 'index.html')

    with flask_app.app_context():
        from app.models import User, Project, Material, AuditRecord, Submission, OperationLog
        db.create_all()
        _ensure_admin(flask_app)

    return flask_app


def _ensure_admin(flask_app):
    from app.models.user import User
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(username='admin', real_name='系统管理员', role='admin', status=1)
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

