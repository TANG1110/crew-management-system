# 导入 Flask 所需模块：蓝图、模板、请求、重定向、路由、会话
from flask import Blueprint, render_template, request, redirect, url_for, session

# 导入自定义数据库操作函数
from db_handler import con_my_sql

# ======================
# 创建管理员蓝图
# name:     蓝图内部标识（admin）
# __name__: 当前模块路径（固定写法）
# ======================
admin_bp = Blueprint("admin", __name__)

# ======================
# 全局拦截器：所有管理员请求前执行
# 作用：未登录 / 非管理员 → 强制跳转到登录页
# ======================
@admin_bp.before_request
def check_admin_login():
    # 判断会话中是否存在用户名，且角色是否为管理员
    if 'user_name' not in session or session.get('role') != 'admin':
        # 不符合则跳转到公共模块的登录页
        return redirect(url_for("public.login"))

# ======================
# 1. 管理员首页
# 功能：显示证书过期预警列表
# ======================
@admin_bp.route("/admin/index")
def index():
    # 二次权限校验
    if "user_name" not in session or session["role"] != "admin":
        return redirect(url_for("public.login"))
    
    # 调用存储过程获取证书过期预警数据
    warn_data = con_my_sql("CALL sp_get_expire_cert()")
    
    # 渲染管理员首页模板，并传递预警数据
    return render_template("admin/index.html", warn_data=warn_data)

# ======================
# 2. 船员多条件搜索
# 功能：支持姓名、电话、部门、船舶、状态、证书状态筛选
# ======================
@admin_bp.route("/admin/search")
def search():
    # 获取前端传递的查询参数（无值则为空字符串）
    name        = request.args.get("name", "").strip()
    phone       = request.args.get("phone", "").strip()
    department  = request.args.get("department", "").strip()
    ship_name   = request.args.get("ship_name", "").strip()
    status      = request.args.get("status", "").strip()
    cert_status = request.args.get("cert_status", "").strip()

    sailors = []  # 存储最终查询结果

    # ======================
    # 情况1：未选证书状态 或 选择【正常】→ 直接查询视图
    # ======================
    if not cert_status or cert_status == "正常":
        sql = "SELECT * FROM v_sailor_all WHERE 1=1"
        params = []
        
        # 动态拼接查询条件
        if name:
            sql += " AND name LIKE %s"
            params.append(f"%{name}%")
        if phone:
            sql += " AND phone LIKE %s"
            params.append(f"%{phone}%")
        if department:
            sql += " AND department LIKE %s"
            params.append(f"%{department}%")
        if ship_name:
            sql += " AND ship_name LIKE %s"
            params.append(f"%{ship_name}%")
        if status:
            sql += " AND status LIKE %s"
            params.append(f"%{status}%")
        if cert_status == "正常":
            sql += " AND cert_status = %s"
            params.append(cert_status)

        # 执行查询
        sailors = con_my_sql(sql, params) or []

    # ======================
    # 情况2：选择【即将过期 / 已过期】→ 调用存储过程
    # ======================
    else:
        sailors = con_my_sql("CALL sp_get_expire_cert()") or []
        filtered = []
        
        # 对存储过程结果二次过滤
        for row in sailors:
            match = True
            if name and name not in row.get("name", ""):
                match = False
            if phone and phone not in row.get("phone", ""):
                match = False
            if department and department not in row.get("department", ""):
                match = False
            if ship_name and ship_name not in row.get("ship_name", ""):
                match = False
            if status and status not in row.get("status", ""):
                match = False
            if row.get("cert_status", "") != cert_status:
                match = False

            if match:
                filtered.append(row)
        sailors = filtered

    # ======================
    # 查询提示信息
    # ======================
    msg = None
    has_search = any([name, phone, department, ship_name, status, cert_status])
    if has_search:
        if not sailors:
            msg = "❌ 未找到符合条件的船员信息"
        else:
            msg = f"✅ 搜索成功，共找到 {len(sailors)} 条数据"

    # 渲染搜索页面
    return render_template("admin/search.html", sailors=sailors, msg=msg)

# ======================
# 3. 数据统计图表
# 功能：性别、证书、年龄、在岗状态统计
# ======================
@admin_bp.route("/admin/chart")
def chart():
    # 1. 性别分布统计
    gender = con_my_sql("SELECT gender as name, COUNT(*) as value FROM sailor_base GROUP BY gender") or []

    # 2. 证书等级分布统计
    level = con_my_sql("""
        SELECT level as name, COUNT(*) as value
        FROM sailor_cert
        WHERE level IS NOT NULL AND level != ''
        GROUP BY level
    """) or []

    # 3. 年龄分段统计（在Python中分组，避免SQL兼容问题）
    raw_ages = con_my_sql("SELECT age FROM sailor_base WHERE age IS NOT NULL AND age != 0") or []
    age_count = {
        "20-25岁": 0,
        "26-30岁": 0,
        "31-40岁": 0,
        "40岁以上": 0
    }
    for row in raw_ages:
        age = row["age"]
        if 20 <= age <= 25:
            age_count["20-25岁"] += 1
        elif 26 <= age <= 30:
            age_count["26-30岁"] += 1
        elif 31 <= age <= 40:
            age_count["31-40岁"] += 1
        else:
            age_count["40岁以上"] += 1

    # 转为 ECharts 所需格式
    age_group = [{"name": k, "value": v} for k, v in age_count.items()]

    # 4. 在岗状态分布
    status = con_my_sql("SELECT status as name, COUNT(*) as value FROM sailor_base WHERE status IS NOT NULL AND status != '' GROUP BY status") or []

    # 渲染图表页
    return render_template("admin/chart.html",
        gender=gender,
        level=level,
        age_group=age_group,
        status=status
    )

# ======================
# 4. 新增船员（GET 展示表单 / POST 提交保存）
# ======================
@admin_bp.route("/admin/add", methods=["GET", "POST"])
def add():
    # GET 请求：返回新增页面
    if request.method == "GET":
        return render_template("admin/add.html")

    # POST 请求：接收表单数据
    name            = request.form.get("name", "").strip()
    gender          = request.form.get("gender")
    age             = request.form.get("age")
    id_card         = request.form.get("id_card")
    phone           = request.form.get("phone")
    family_phone    = request.form.get("family_phone")
    address         = request.form.get("address", "")
    contract_term   = request.form.get("contract_term", "")
    status          = request.form.get("status")
    password        = request.form.get("password")
    level           = request.form.get("level", "")
    cert_no         = request.form.get("cert_no", "")
    cert_valid      = request.form.get("cert_valid", None)

    # 插入船员基础信息
    sql_base = """
    INSERT INTO sailor_base
    (name, gender, age, id_card, phone, family_phone, address, contract_term, status)
    VALUES(%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    success = con_my_sql(sql_base, (
        name, gender, age, id_card, phone, family_phone,
        address, contract_term, status
    ))

    # 判断基础信息是否插入成功
    if not success:
        return '''<script>alert("插入船员信息失败！");history.back();</script>'''

    # 获取刚插入的船员ID
    res = con_my_sql("SELECT sailor_id FROM sailor_base WHERE name=%s", (name,))
    if not res:
        return '''<script>alert("未找到刚插入的船员！");history.back();</script>'''

    sid = res[0]["sailor_id"]

    # 插入登录账号（默认用户名=姓名）
    sql_user = """
    INSERT INTO sys_user (username, password, role, sailor_id)
    VALUES(%s, %s, 'sailor', %s)
    """
    con_my_sql(sql_user, (name, password, sid))

    # 插入证书信息
    if level:
        if not cert_valid:
            cert_valid = "2099-01-01"
        
        sql_cert = """
        INSERT INTO sailor_cert (sailor_id, cert_no, cert_valid, level)
        VALUES(%s, %s, %s, %s)
        """
        con_my_sql(sql_cert, (sid, cert_no, cert_valid, level))

    # 添加成功，跳转到搜索页
    return '''<script>alert("添加成功！");location.href="/admin/search";</script>'''

# ======================
# 5. 删除船员（级联删除账号、证书、任务）
# ======================
@admin_bp.route("/admin/delete", methods=["GET", "POST"])
def delete():
    # GET：展示删除页面
    if request.method == "GET":
        return render_template("admin/delete.html")

    # POST：获取姓名并执行删除
    name = request.form.get("name", "").strip()
    if not name:
        return render_template("admin/delete.html", msg="❌ 请输入要删除的船员姓名")

    # 查询船员ID
    res = con_my_sql("SELECT sailor_id FROM sailor_base WHERE name = %s", (name,))
    if not res:
        return render_template("admin/delete.html", msg="❌ 未找到该船员")

    sid = res[0]["sailor_id"]

    # 级联删除所有关联数据
    con_my_sql("DELETE FROM sys_user     WHERE sailor_id = %s", (sid,))
    con_my_sql("DELETE FROM sailor_cert  WHERE sailor_id = %s", (sid,))
    con_my_sql("DELETE FROM sailor_task  WHERE sailor_id = %s", (sid,))
    con_my_sql("DELETE FROM sailor_base  WHERE sailor_id = %s", (sid,))

    return render_template("admin/delete.html", msg="✅ 船员及所有关联信息已彻底删除！")

# ======================
# 6. 修改船员信息 
# ======================
@admin_bp.route("/admin/edit", methods=["GET", "POST"])
def edit():
    # GET：按姓名查询并回填表单
    if request.method == "GET":
        name = request.args.get("name", "")
        sailor = None
        if name:
            res = con_my_sql("SELECT * FROM v_sailor_all WHERE name=%s", (name,))
            if res:
                sailor = res[0]
        return render_template("admin/edit.html", sailor=sailor)

    # POST：接收修改数据并更新
    sailor_id       = request.form.get("sailor_id")
    name            = request.form.get("name")
    gender          = request.form.get("gender")
    age             = request.form.get("age")
    id_card         = request.form.get("id_card")
    phone           = request.form.get("phone")
    family_phone    = request.form.get("family_phone")
    address         = request.form.get("address")
    contract_term   = request.form.get("contract_term")
    status          = request.form.get("status")
    level           = request.form.get("level", "").strip()
    cert_no         = request.form.get("cert_no", "").strip()
    cert_valid      = request.form.get("cert_valid", "").strip()

    # 非空校验
    if not level:
        return '''<script>alert("请填写船员等级！");history.go(-1);</script>'''
    if not cert_valid:
        return '''<script>alert("请填写证书有效期！");history.go(-1);</script>'''

    # 更新基础信息
    con_my_sql("""
        UPDATE sailor_base SET
        name=%s, gender=%s, age=%s, id_card=%s, phone=%s,
        family_phone=%s, address=%s, contract_term=%s, status=%s
        WHERE sailor_id=%s
    """, (name, gender, age, id_card, phone, family_phone, address, contract_term, status, sailor_id))

    # ========== 修复点：改用 UPDATE 更新证书，不再新增数据 ==========
    sql_update_cert = """
        UPDATE sailor_cert 
        SET level=%s, cert_no=%s, cert_valid=%s 
        WHERE sailor_id=%s
    """
    con_my_sql(sql_update_cert, (level, cert_no, cert_valid, sailor_id))

    return '''<script>alert("修改成功！");location.href="/admin/search";</script>'''



# ======================
# 7. 分配工作任务
# ======================
@admin_bp.route("/admin/task", methods=["GET", "POST"])
def task():
    if request.method == "GET":
        return render_template("admin/task.html")

    # 获取表单数据
    name        = request.form.get("name")
    ship_name   = request.form.get("ship_name")
    department  = request.form.get("department")
    position    = request.form.get("position")
    shift       = request.form.get("shift", "白班")
    board_date  = request.form.get("board_date", None)

    # 根据姓名查船员ID
    res = con_my_sql("SELECT sailor_id FROM sailor_base WHERE name=%s", (name,))
    if not res:
        return '''<script>alert("无此船员！");history.back();</script>'''

    sid = res[0]["sailor_id"]

    # 1. 查询该船员是否已有任务记录
    exist_task = con_my_sql("SELECT * FROM sailor_task WHERE sailor_id=%s", (sid,))

    if exist_task:
        # 已有记录 → 执行更新
        sql_task = """
            UPDATE sailor_task
            SET ship_name=%s, department=%s, position=%s, shift=%s, board_date=%s
            WHERE sailor_id=%s
        """
        con_my_sql(sql_task, (ship_name, department, position, shift, board_date, sid))
    else:
        # 无记录 → 执行新增
        sql_task = """
            INSERT INTO sailor_task
            (sailor_id, ship_name, department, position, shift, board_date)
            VALUES(%s,%s,%s,%s,%s,%s)
        """
        con_my_sql(sql_task, (sid, ship_name, department, position, shift, board_date))

    # 更新状态为在岗
    con_my_sql("UPDATE sailor_base SET status='在岗' WHERE sailor_id=%s", (sid,))

    return '''<script>alert("任务分配成功！");location.href="/admin/task";</script>'''

# ======================
# 8. 通知管理（发布+列表展示）
# ======================
@admin_bp.route("/admin/notice", methods=["GET", "POST"])
def notice():
    # POST：发布通知
    if request.method == "POST":
        title = request.form.get("title")
        content = request.form.get("content")
        
        con_my_sql("""
            INSERT INTO notice (title, content, create_time) 
            VALUES (%s, %s, NOW())
        """, (title, content))
        return '''<script>alert("发布成功");location.href="/admin/notice";</script>'''

    # GET：查询所有通知，按时间倒序
    notice_list = con_my_sql("SELECT * FROM notice ORDER BY create_time DESC")
    return render_template("admin/notice.html", notices=notice_list)

# ======================
# 9. 删除通知（仅管理员）
# ======================
@admin_bp.route("/admin/notice/delete/<int:notice_id>", methods=["POST"])
def delete_notice(notice_id):
    # 权限验证
    if session.get("role") != "admin":
        return redirect(url_for("public.login"))
    
    # 根据主键删除通知
    con_my_sql("DELETE FROM notice WHERE notice_id = %s", (notice_id,))
    return redirect(url_for("admin.notice"))

# ======================
# 10. 重置用户密码
# ======================
@admin_bp.route("/admin/repwd", methods=["GET", "POST"])
def repwd():
    if request.method == "GET":
        return render_template("admin/repwd.html")

    # 获取用户名与新密码
    username = request.form.get("username")
    new_pwd  = request.form.get("new_pwd")

    # 非空判断
    if not username or not new_pwd:
        return '''<script>alert("用户名和新密码不能为空！");history.back();</script>'''

    # 根据用户名更新密码
    affected = con_my_sql("UPDATE sys_user SET password=%s WHERE username=%s", (new_pwd, username))

    if affected:
        return '''<script>alert("密码重置成功！");location.href="/admin/repwd";</script>'''
    else:
        return '''<script>alert("重置失败：该用户名不存在！");history.back();</script>'''

# ======================
# 11. 用户列表（不展示密码，安全规范）
# ======================
@admin_bp.route("/admin/userlist")
def userlist():
    # 不查询 password 字段，符合安全要求
    users = con_my_sql("SELECT user_id, sailor_id, username, role, create_time FROM sys_user")
    return render_template("admin/userlist.html", users=users)