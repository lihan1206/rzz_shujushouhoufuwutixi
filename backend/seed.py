import os
import shutil
import uuid
import random
from datetime import datetime, timedelta, date
from app import create_app
from app.extensions import db
from app.models.user import User
from app.models.project import Project
from app.models.material import Material
from app.models.audit import AuditRecord
from app.models.submission import Submission
from app.models.log import OperationLog

app = create_app()

IMAGES = [
    {
        "source": r"C:\Users\Administrator\.gemini\antigravity-ide\brain\61175b5a-a821-40a8-8766-a0baccc30300\erp_system_dashboard_1780637617482.png",
        "original_name": "erp_screenshot.png"
    },
    {
        "source": r"C:\Users\Administrator\.gemini\antigravity-ide\brain\61175b5a-a821-40a8-8766-a0baccc30300\mobile_app_home_1780637632805.png",
        "original_name": "app_home_screenshot.png"
    },
    {
        "source": r"C:\Users\Administrator\.gemini\antigravity-ide\brain\61175b5a-a821-40a8-8766-a0baccc30300\data_visualization_dashboard_1780637653141.png",
        "original_name": "data_dashboard_screenshot.png"
    }
]

def generate_random_date(start_date, end_date):
    time_between_dates = end_date - start_date
    days_between_dates = time_between_dates.days
    random_number_of_days = random.randrange(days_between_dates)
    return start_date + timedelta(days=random_number_of_days)

def seed_database():
    with app.app_context():
        # Clear existing non-admin users and all data
        db.session.query(OperationLog).delete()
        db.session.query(Submission).delete()
        db.session.query(AuditRecord).delete()
        db.session.query(Material).delete()
        db.session.query(Project).delete()
        User.query.filter(User.username != 'admin').delete()
        db.session.commit()

        # Get Admin User
        admin = User.query.filter_by(username='admin').first()

        # Add Users
        users = [
            User(username='zhangsan', real_name='张三', role='user', status=1),
            User(username='lisi', real_name='李四', role='user', status=1),
            User(username='wangwu', real_name='王五', role='user', status=1),
            User(username='zhaoliu', real_name='赵六', role='admin', status=1),
        ]
        for u in users:
            u.set_password('12345678')
            db.session.add(u)
        db.session.commit()

        user_list = [admin] + users
        regular_users = users[:3]

        # Add Projects
        projects_data = [
            {
                "name": "智能云ERP企业管理系统",
                "version": "V2.0",
                "copyright_owner": "北京智云科技有限公司",
                "category": "企业管理软件",
                "dev_language": "Java, Vue, JavaScript",
                "run_env": "CentOS 7, MySQL 8.0, Nginx, JDK 11",
                "brief": "一款面向中小企业的全能型ERP管理系统，涵盖采购、销售、库存、财务等核心业务。",
                "func_desc": "1. 采购管理：自动补货提醒与供应商评估；\n2. 销售管理：客户关系追踪与订单全生命周期管理；\n3. 财务管理：多维度营收报表与自动对账。",
                "status": "granted",
                "created_by": users[0].id
            },
            {
                "name": "智享生活家智能家居控制APP",
                "version": "V1.5.0",
                "copyright_owner": "深圳智享生活科技有限公司",
                "category": "智能家居应用",
                "dev_language": "Swift, Kotlin, Flutter, Dart",
                "run_env": "iOS 13.0+, Android 8.0+",
                "brief": "智享生活家是一款全场景智能家居控制应用，提供设备智联、场景定制等功能。",
                "func_desc": "1. 设备智联：一键扫描并接入各类智能家电；\n2. 场景模式：支持离家、回家、睡眠等一键模式；\n3. 语音助手：集成智能语音控制模块。",
                "status": "submitted",
                "created_by": users[1].id
            },
            {
                "name": "天眼城市交通大数据分析平台",
                "version": "V3.1",
                "copyright_owner": "杭州天眼数据智能技术有限公司",
                "category": "数据分析系统",
                "dev_language": "Python, Go, React, TypeScript",
                "run_env": "Ubuntu 20.04, PostgreSQL, Redis, Kubernetes",
                "brief": "汇聚城市交通各个节点的数据，通过先进的数据挖掘和可视化技术，为交通疏导提供决策支持。",
                "func_desc": "1. 实时监控：路网拥堵态势实时大屏展示；\n2. 轨迹分析：车辆通行轨迹大数据回溯与研判；\n3. 智能调度：结合AI算法优化信号灯配时策略。",
                "status": "pending",
                "created_by": users[2].id
            },
            {
                "name": "在线教育微课学习管理系统",
                "version": "V1.0",
                "copyright_owner": "上海学堂在线教育科技有限公司",
                "category": "教育软件",
                "dev_language": "PHP, Vue.js, HTML5",
                "run_env": "Linux, Apache, MySQL 5.7",
                "brief": "为中小学提供的微课学习与班级管理平台，支持课程在线观看与作业提交。",
                "func_desc": "1. 课程中心：支持视频、文档多种格式课件；\n2. 互动答疑：师生实时在线互动讨论；\n3. 作业系统：自动批改客观题并生成学情分析报告。",
                "status": "draft",
                "created_by": users[0].id
            },
            {
                "name": "智慧医疗电子病历管理系统",
                "version": "V4.2",
                "copyright_owner": "广州康信医疗科技有限公司",
                "category": "医疗软件",
                "dev_language": "C#, .NET Core, Vue",
                "run_env": "Windows Server 2019, SQL Server 2017",
                "brief": "全面数字化的电子病历管理解决方案，实现患者信息互通与临床辅助决策。",
                "func_desc": "1. 电子病历书写：提供丰富的临床医疗模板；\n2. 医嘱管理：智能防错提示，药品禁忌拦截；\n3. 统计查询：支持复杂的科研数据多维检索。",
                "status": "approved",
                "created_by": users[1].id
            }
        ]

        inserted_projects = []
        for i, pd in enumerate(projects_data):
            start_date = generate_random_date(date(2022, 1, 1), date(2023, 6, 1))
            end_date = start_date + timedelta(days=random.randint(90, 360))
            pub_date = end_date + timedelta(days=random.randint(10, 60)) if pd['status'] in ['submitted', 'accepted', 'granted'] else None
            
            proj = Project(
                name=pd['name'],
                version=pd['version'],
                copyright_owner=pd['copyright_owner'],
                dev_start_date=start_date,
                dev_end_date=end_date,
                first_publish_date=pub_date,
                category=pd['category'],
                dev_language=pd['dev_language'],
                run_env=pd['run_env'],
                brief=pd['brief'],
                func_desc=pd['func_desc'],
                status=pd['status'],
                created_by=pd['created_by'],
                created_at=datetime.utcnow() - timedelta(days=random.randint(10, 100))
            )
            db.session.add(proj)
            db.session.flush()
            inserted_projects.append(proj)
            
            # For each project, copy a relevant image if possible and create Material
            image_info = None
            if i == 0:
                image_info = IMAGES[0]
            elif i == 1:
                image_info = IMAGES[1]
            elif i == 2:
                image_info = IMAGES[2]
            else:
                image_info = random.choice(IMAGES)
                
            stored_filename = f"{uuid.uuid4().hex}.png"
            dest_path = os.path.join(app.config['UPLOAD_FOLDER'], stored_filename)
            shutil.copy2(image_info['source'], dest_path)
            
            mat1 = Material(
                project_id=proj.id,
                file_type='screenshot',
                original_name=image_info['original_name'],
                stored_name=stored_filename,
                file_size=os.path.getsize(dest_path),
                upload_time=proj.created_at + timedelta(days=2),
                uploaded_by=proj.created_by
            )
            
            mat2 = Material(
                project_id=proj.id,
                file_type='source',
                original_name=f"source_code_{proj.version}.zip",
                stored_name=f"{uuid.uuid4().hex}.zip",
                file_size=random.randint(1000000, 50000000),
                upload_time=proj.created_at + timedelta(days=3),
                uploaded_by=proj.created_by
            )
            
            db.session.add(mat1)
            db.session.add(mat2)

            # Generate audits
            if proj.status in ['approved', 'submitted', 'granted', 'accepted']:
                audit = AuditRecord(
                    project_id=proj.id,
                    auditor_id=admin.id,
                    audited_at=proj.created_at + timedelta(days=5),
                    status='approved',
                    comment='材料齐全，功能描述清晰，截图规范，符合软著申请初步审核标准。'
                )
                db.session.add(audit)
                
            if proj.status == 'rejected':
                audit = AuditRecord(
                    project_id=proj.id,
                    auditor_id=admin.id,
                    audited_at=proj.created_at + timedelta(days=5),
                    status='needs_supplement',
                    comment='软件截图不清晰，且源代码缺少前30页和后30页。'
                )
                db.session.add(audit)

            # Generate submissions
            if proj.status in ['submitted', 'accepted', 'granted']:
                sub = Submission(
                    project_id=proj.id,
                    submit_time=proj.created_at + timedelta(days=7),
                    updated_by=admin.id,
                    receipt_no=f"CP{datetime.utcnow().strftime('%Y%m%d')}{random.randint(1000, 9999)}",
                    status='granted' if proj.status == 'granted' else 'pending',
                    remark='已向版权局提交全部纸质及电子版材料。',
                    channel='online'
                )
                db.session.add(sub)

        # Generate some operation logs
        actions = ['登录', '创建项目', '上传材料', '修改密码', '审核项目']
        for _ in range(20):
            u = random.choice(user_list)
            log = OperationLog(
                user_id=u.id,
                username=u.username,
                action=random.choice(actions),
                target='系统' if random.random() > 0.5 else '项目数据',
                detail='执行了标准操作',
                ip='127.0.0.1',
                created_at=datetime.utcnow() - timedelta(hours=random.randint(1, 200))
            )
            db.session.add(log)

        db.session.commit()
        print("Database seeding completed successfully!")

if __name__ == '__main__':
    seed_database()
