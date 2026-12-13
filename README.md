# 船员档案与公告管理系统

基于 Flask 和 MySQL 管理船员档案、证书到期状态、岗位任务与公告，并区分管理人员与船员角色。

## 本地启动

需要 Python 3.10+ 和 MySQL 8。新建数据库 sailor_demo，在新建数据库内导入 schema.sql。结构文件包含项目需要的表和视图，可使用虚构资料录入测试数据。

~~~powershell
python -m venv .venv
.venv/Scripts/python.exe -m pip install -r requirements.txt
$env:DB_HOST = '127.0.0.1'
$env:DB_PORT = '3306'
$env:DB_NAME = 'sailor_demo'
$env:DB_USER = 'root'
$env:DB_PASSWORD = '替换为本机 MySQL 密码'
$env:FLASK_SECRET_KEY = (python -c "import secrets; print(secrets.token_hex(32))")
.venv/Scripts/python.exe run.py
~~~

打开终端显示的本地地址。可在空库通过下列 SQL 创建本地演示管理员。请替换示例测试口令。

~~~sql
INSERT INTO sys_user (username, password, role) VALUES ('demo_admin', 'local-demo-password', 'admin');
~~~

## 目录

- run.py 提供 Flask 应用入口。
- templates/ 和 static/ 保存页面模板与静态资源。
- schema.sql 提供数据库结构，导入目标应为新建的本地测试库。

当前代码面向本地课程项目演示。账号、情绪记录和船员资料请使用虚构数据。
