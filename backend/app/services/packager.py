import os
import zipfile
from datetime import datetime
from app.models.material import Material


def pack_project_materials(project, config):
    upload_dir = os.path.join(config['UPLOAD_FOLDER'], str(project.id))
    gen_dir = os.path.join(config['GENERATED_FOLDER'], str(project.id))

    date_str = datetime.now().strftime('%Y%m%d')
    zip_name = f'{project.name}_{project.version}_申请材料_{date_str}.zip'
    zip_path = os.path.join(config['GENERATED_FOLDER'], zip_name)

    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zf:
        # 打包上传的材料
        materials = Material.query.filter_by(project_id=project.id).all()
        for mat in materials:
            src = os.path.join(upload_dir, mat.stored_name)
            if os.path.exists(src):
                # 按类型分目录存放
                arc_dir = _type_dir(mat.file_type)
                zf.write(src, os.path.join(arc_dir, mat.original_name))

        # 打包生成的文档
        if os.path.exists(gen_dir):
            for fname in os.listdir(gen_dir):
                fpath = os.path.join(gen_dir, fname)
                if os.path.isfile(fpath):
                    zf.write(fpath, os.path.join('生成文档', fname))

    return zip_path


def _type_dir(file_type):
    mapping = {
        'source': '源代码',
        'manual': '说明文档',
        'screenshot': '界面截图',
        'other': '其他材料',
    }
    return mapping.get(file_type, '其他材料')
