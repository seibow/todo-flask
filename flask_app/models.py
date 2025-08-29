from flask_app import db, bcrypt
from flask_login import UserMixin
from sqlalchemy.sql import func

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(64), unique=True)
    username = db.Column(db.String(64), unique=True)
    password = db.Column(db.String(128))
    created_at = db.Column(db.DateTime, server_default=func.utc_timestamp(), nullable=False)

    tasks = db.relationship('Task', back_populates='user')

    def set_user(self, email, username, password):
        self.email = email
        self.username = username
        self.password = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.password, password)
        
class Task(db.Model):
    __tablename__ = 'tasks'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(64), nullable=False)
    detail = db.Column(db.String(128))
    end_time = db.Column(db.DateTime, nullable=False)
    created_at = db.Column(db.DateTime, server_default=func.utc_timestamp(), nullable=False)
    updated_at = db.Column(db.DateTime, onupdate=func.utc_timestamp(), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    is_done = db.Column(db.Boolean, default=False)

    user = db.relationship('User', back_populates='tasks')

    
