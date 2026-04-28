from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password_hash = db.Column('password', db.String(255), nullable=False)
    name = db.Column(db.String(50), nullable=False)
    gender = db.Column(db.Enum('男', '女'), nullable=False)
    class_name = db.Column(db.String(50))
    role = db.Column(db.Enum('student', 'admin'), default='student')
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    registrations = db.relationship('Registration', backref='user', lazy=True, foreign_keys='Registration.user_id')
    reviews = db.relationship('Registration', backref='reviewer', lazy=True, foreign_keys='Registration.reviewed_by')
    results_entered = db.relationship('Result', backref='entered_by_user', lazy=True, foreign_keys='Result.entered_by')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def is_admin(self):
        return self.role == 'admin'
    
    def __repr__(self):
        return f'<User {self.username}>'

class Event(db.Model):
    __tablename__ = 'events'
    
    id = db.Column(db.Integer, primary_key=True)
    event_name = db.Column(db.String(100), nullable=False)
    event_type = db.Column(db.Enum('田赛', '径赛', '集体项目'), nullable=False)
    gender = db.Column(db.Enum('男', '女', '男女不限'), nullable=False)
    max_participants = db.Column(db.Integer, default=50)
    location = db.Column(db.String(100))
    event_date = db.Column(db.Date)
    event_time = db.Column(db.Time)
    status = db.Column(db.Enum('报名中', '已截止', '已结束'), default='报名中')
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.now)
    updated_at = db.Column(db.DateTime, default=datetime.now, onupdate=datetime.now)
    
    registrations = db.relationship('Registration', backref='event', lazy=True)
    
    def get_current_participants(self):
        return Registration.query.filter_by(event_id=self.id, status='已通过').count()
    
    def is_full(self):
        return self.get_current_participants() >= self.max_participants
    
    def __repr__(self):
        return f'<Event {self.event_name}>'

class Registration(db.Model):
    __tablename__ = 'registrations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey('events.id'), nullable=False)
    status = db.Column(db.Enum('待审核', '已通过', '已拒绝'), default='待审核')
    register_time = db.Column(db.DateTime, default=datetime.now)
    review_time = db.Column(db.DateTime)
    reviewed_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    result = db.relationship('Result', backref='registration', uselist=False, lazy=True)
    
    def __repr__(self):
        return f'<Registration user_id={self.user_id} event_id={self.event_id}>'

class Result(db.Model):
    __tablename__ = 'results'
    
    id = db.Column(db.Integer, primary_key=True)
    registration_id = db.Column(db.Integer, db.ForeignKey('registrations.id'), nullable=False)
    score = db.Column(db.Float)
    score_text = db.Column(db.String(100))
    rank = db.Column(db.Integer)
    entered_at = db.Column(db.DateTime, default=datetime.now)
    entered_by = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    def __repr__(self):
        return f'<Result registration_id={self.registration_id} rank={self.rank}>'
