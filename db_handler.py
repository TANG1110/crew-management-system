import os
# 导入 pymysql 库，用于 Python 连接 MySQL 数据库
import pymysql

# 导入 DictCursor，作用是让查询结果返回【字典格式】，方便取值
from pymysql.cursors import DictCursor

# 定义通用数据库操作函数
# sql_code：要执行的 SQL 语句（必传）
# params：可选参数，用于防 SQL 注入的参数化查询（不传就是 None）
def con_my_sql(sql_code, params=None):
    # 初始化连接对象为 None，防止未定义报错
    conn = None

    try:
        # ========== 1. 建立数据库连接 ==========
        conn = pymysql.connect(
            host=os.getenv('DB_HOST', '127.0.0.1'),          # 数据库地址：本机（固定）
            port=int(os.getenv('DB_PORT', '3306')),                 # MySQL 端口：默认 3306
            user=os.getenv('DB_USER', 'root'),               # 数据库用户名：默认 root
            password=os.environ['DB_PASSWORD'],  # 数据库密码
            database=os.getenv('DB_NAME', 'sailor_demo'), # 要连接的数据库名
            charset="utf8mb4"         # 字符集（支持表情、中文）
        )

        # 如果断开了自动重连（防止报错）
        conn.ping(reconnect=True)

        # 创建游标（相当于“操作手柄”，用来执行 SQL）
        # DictCursor：返回字典格式，而不是元组
        cursor = conn.cursor(DictCursor)

        # ========== 2. 执行 SQL 语句 ==========
        if params:
            # 如果传了参数，就用参数化执行（防 SQL 注入）
            cursor.execute(sql_code, params)
        else:
            # 没传参数，直接执行 SQL
            cursor.execute(sql_code)

        # 把 SQL 转大写 + 去空格，用于判断是什么类型语句
        sql_upper = sql_code.strip().upper()

        # ========== 3. 如果是增删改，需要提交事务 ==========
        if not sql_upper.startswith(("SELECT", "CALL")):
            conn.commit()  # 提交，让修改生效

        # ========== 4. 如果是查询或存储过程，返回数据 ==========
        if sql_upper.startswith(("SELECT", "CALL")):
            data = cursor.fetchall()  # 获取所有结果
        else:
            data = cursor.rowcount > 0  # 返回是否执行成功

        # 关闭游标
        cursor.close()
        # 关闭数据库连接
        conn.close()

        # 返回结果给调用者
        return data

    # ========== 异常捕获：数据库出错时执行 ==========
    except pymysql.MySQLError as err_message:
        print("数据库错误：", err_message)  # 打印错误
        if conn:
            try:
                conn.rollback()  # 回滚事务（出错撤销操作）
                conn.close()      # 关闭连接
            except:
                pass
        return False  # 失败返回 False