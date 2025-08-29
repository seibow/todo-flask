from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_bcrypt import Bcrypt
from flask_login import LoginManager

db = SQLAlchemy()
migrate = Migrate()
bcrypt = Bcrypt()
login_manager = LoginManager()

app = Flask(__name__)
app.secret_key = 'dev-secret-key'

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://todo_user:MySQL_DB_Pass@localhost/ToDo_DB?charset=utf8'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
migrate.init_app(app, db)
bcrypt.init_app(app)
login_manager.init_app(app)

from flask_app.models import User

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)
