# 导入 Flask 核心模块
from flask import Blueprint, render_template, request, redirect, url_for, session

# 导入数据库操作函数
from db_handler import con_my_sql

# ==========================
# 创建【船员】蓝图
# 作用：统一管理船员端所有路由
# ==========================
sailor_bp = Blueprint("sailor", __name__)

# ==========================
# 全局拦截：所有船员页面访问前必须登录
# 未登录 或 不是船员角色 → 强制跳转到登录页
# ==========================
@sailor_bp.before_request
def check_sailor_login():
    # 判断会话中是否有用户名，且角色是否为 sailor
    if 'user_name' not in session or session.get('role') != 'sailor':
        return redirect(url_for("public.login"))

# ==========================
# 1. 船员个人信息页
# 功能：从视图中查询并展示当前登录船员的全部信息
# ==========================
@sailor_bp.route("/sailor/information")
def information():
    # 从会话中获取当前登录船员的 ID
    sailor_id = session.get("sailor_id")

    # 从视图 v_sailor_all 中查询该船员完整信息
    info = con_my_sql("SELECT * FROM v_sailor_all WHERE sailor_id=%s", (sailor_id,))

    # 如果没有查到信息，给出提示
    if not info:
        return "暂无个人信息"

    # 查到信息，渲染到前端页面
    return render_template("sailor/information.html", info=info[0])

# ==========================
# 2. 船员修改个人信息
# 功能：仅允许修改电话、家属电话、地址三项非核心信息
# ==========================
@sailor_bp.route("/sailor/edit", methods=["GET", "POST"])
def edit():
    # 获取当前登录船员 ID
    sailor_id = session.get("sailor_id")

    # ============== POST：提交修改 ==============
    if request.method == "POST":
        # 获取表单提交的三项信息
        phone = request.form.get("phone", "")
        family_phone = request.form.get("family_phone", "")
        address = request.form.get("address", "")

        # 执行更新语句
        update_sql = """
        UPDATE sailor_base SET phone=%s, family_phone=%s, address=%s WHERE sailor_id=%s
        """
        con_my_sql(update_sql, (phone, family_phone, address, sailor_id))

        # 修改成功弹窗提示并刷新页面
        return '''<script>alert("修改成功！");location.href="/sailor/edit";</script>'''

    # ============== GET：进入修改页面（回填数据） ==============
    info = con_my_sql("SELECT * FROM sailor_base WHERE sailor_id=%s", (sailor_id,))

    if not info:
        return "暂无数据"

    # 渲染修改页面，把当前信息回填到表单
    return render_template("sailor/edit.html", info=info[0])

# ==========================
# 3. 船员岗位与证书页
# 功能：展示分配的岗位任务 + 本人证书信息
# ==========================
@sailor_bp.route("/sailor/task")
def task():
    # 获取当前登录船员 ID
    sailor_id = session.get("sailor_id")

    # 查询该船员的岗位任务信息
    task_info = con_my_sql("SELECT * FROM sailor_task WHERE sailor_id=%s", (sailor_id,))

    # 查询该船员的证书信息
    cert_info = con_my_sql("SELECT * FROM sailor_cert WHERE sailor_id=%s", (sailor_id,))

    # 如果有数据取第一条，没有则为 None
    task = task_info[0] if task_info else None
    cert = cert_info[0] if cert_info else None

    # 渲染页面，传递任务和证书数据
    return render_template("sailor/task.html", task=task, cert=cert)

# ==========================
# 4. 船员首页（查看通知）
# 功能：显示欢迎信息 + 系统全部通知公告
# ==========================
@sailor_bp.route("/sailor/index")
def index():
    # 获取当前登录船员 ID
    sailor_id = session.get("sailor_id")

    # 查询船员姓名，用于页面欢迎语
    info = con_my_sql("SELECT name FROM sailor_base WHERE sailor_id=%s", (sailor_id,))

    # 查询所有通知，按时间倒序排列
    notices = con_my_sql("SELECT * FROM notice ORDER BY create_time DESC")

    # 渲染首页，传递通知和个人信息
    return render_template("sailor/index.html",
                           notices=notices,
                           info=info[0] if info else None)