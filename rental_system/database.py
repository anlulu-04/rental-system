from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


def init_db(app):
    # MySQL 配置
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://ann:20041103an@localhost/rental_system?charset=utf8mb4'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_ENGINE_OPTIONS'] = {
        'pool_recycle': 280,
        'pool_pre_ping': True
    }

    db.init_app(app)

    with app.app_context():
        db.create_all()