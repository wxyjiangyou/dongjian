# 高数错题本与心理疏导网站（Django）

本项目是一个面向学生的学习辅助网站，核心功能包括：

- 高数错题本：支持拍照上传错题、为错题打标签（按章节 / 知识点）、筛选与复习。
- 复习工具：按标签、时间和掌握程度查看错题，提供基础复习推荐。
- 心理疏导助手（规则版）：通过简单的规则引擎进行情绪陪伴与学习建议，后续可升级为接入大模型 API。

## 开发环境快速开始

```bash
# 1. 创建并激活虚拟环境（示例命令，按自己习惯调整）
python -m venv .venv

# Windows PowerShell
.venv\\Scripts\\Activate.ps1

# 2. 安装依赖
pip install -r requirements.txt

# 3. 初始化数据库（第一次运行时）
python manage.py migrate

# 4. 启动开发服务器
python manage.py runserver
```

## 项目结构（规划）

- `manage.py`：Django 管理入口。
- `config/`：项目配置（settings、urls、wsgi 等）。
- `accounts/`：用户与学生档案相关功能。
- `questions/`：高数错题本（图片上传、标签、状态、复习）。
- `counseling/`：心理疏导聊天与规则引擎。
- `dashboard/`：学习与情绪统计仪表盘。
- `templates/`：通用模板（布局、导航栏等）。
- `static/`：CSS/JS/图片等静态资源。
- `media/`：用户上传的错题图片（开发环境下）。


