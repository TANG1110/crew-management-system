import os
# 从 flask 库中导入 Flask 类，用于创建 Web 应用实例
from flask import Flask

# 导入三个蓝图模块，分别对应公共路由、管理员路由、船员路由
from routes.public_routes import public_bp
from routes.admin_routes import admin_bp
from routes.sailor_routes import sailor_bp

# 创建 Flask 应用实例，__name__ 是当前文件的模块名，固定写法
app = Flask(__name__)

# 设置会话（Session）加密密钥，用于登录状态、数据加密，必须配置否则无法使用Session
app.secret_key = os.environ['FLASK_SECRET_KEY']

# 注册 公共蓝图（包含登录、退出等公共功能）
app.register_blueprint(public_bp)

# 注册 管理员蓝图（包含所有管理员后台功能）
app.register_blueprint(admin_bp)

# 注册 船员蓝图（包含所有船员个人中心功能）
app.register_blueprint(sailor_bp)

# 判断当前文件是否作为程序入口文件运行
if __name__ == "__main__":
    # 启动 Flask  Web 服务器，debug=False 表示开启调试模式，修改代码后自动重启
    app.run(debug=False)