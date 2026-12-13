# 导入 Flask 核心模块
from flask import Blueprint, render_template, request, redirect, url_for, session

# 导入自定义数据库操作函数
from db_handler import con_my_sql

# ==========================
# 创建公共蓝图（public）
# 作用：存放登录、退出、首页等公共路由
# ==========================
public_bp = Blueprint("public", __name__)

# ==========================
# 1. 网站根路由（访问 http://localhost:5000/ 进入）
# 功能：自动判断登录状态，跳对应主页
# ==========================
@public_bp.route('/')
def index():
    # 判断用户是否已登录（session 中存在 user_name）
    if 'user_name' in session:
        # 如果是管理员 → 跳管理员首页
        if session['role'] == 'admin':
            return redirect(url_for("admin.index"))
        # 如果是船员 → 跳船员首页
        else:
            return redirect(url_for("sailor.index"))
    # 未登录 → 显示登录页面
    return render_template("login.html")

# ==========================
# 2. 登录路由
# 支持 GET（显示页面）、POST（提交账号密码）
# ==========================
@public_bp.route('/login', methods=['GET', 'POST'])
def login():
    # 定义错误提示信息，初始为无错误
    error = None

    # ============== POST：提交登录表单 ==============
    if request.method == 'POST':
        # 从表单获取用户名
        user_name = request.form.get('user_name')
        # 从表单获取密码
        password = request.form.get('password')

        # SQL 查询：根据用户名、密码匹配用户
        sql = "SELECT * FROM sys_user WHERE username=%s AND password=%s"
        # 执行查询，得到用户信息
        user = con_my_sql(sql, (user_name, password))

        # 如果查询到用户 → 登录成功
        if user:
            # 将用户名存入 session
            session['user_name'] = user[0]['username']
            # 将角色存入 session（admin / sailor）
            session['role'] = user[0]['role']
            # 将船员ID存入 session（管理员为NULL）
            session['sailor_id'] = user[0]['sailor_id']

            # 根据角色跳转到不同首页
            if session['role'] == 'admin':
                return redirect(url_for('admin.index'))
            else:
                return redirect(url_for('sailor.index'))
        # 未查询到用户 → 登录失败
        else:
            error = "用户名或密码错误"

    # ============== GET：直接访问登录页 ==============
    return render_template("login.html", error=error)

# ==========================
# 3. 退出登录
# 功能：清空 session，返回登录页
# ==========================
@public_bp.route('/logout')
def logout():
    # 清空所有会话信息（退出登录）
    session.clear()
    # 重定向到公共模块首页（登录页）
    return redirect(url_for("public.index"))