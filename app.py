from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from datetime import datetime
from config import config
from models import db, User, Event, Registration, Result

app = Flask(__name__)
app.config.from_object(config['default'])

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message = '请先登录后再访问此页面'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    if current_user.is_authenticated:
        if current_user.is_admin():
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('登录成功！', 'success')
            if user.is_admin():
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('student_dashboard'))
        else:
            flash('用户名或密码错误，请重试', 'danger')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        name = request.form.get('name')
        gender = request.form.get('gender')
        class_name = request.form.get('class_name')
        
        if User.query.filter_by(username=username).first():
            flash('该用户名已存在，请使用其他用户名', 'danger')
            return redirect(url_for('register'))
        
        new_user = User(
            username=username,
            name=name,
            gender=gender,
            class_name=class_name,
            role='student'
        )
        new_user.set_password(password)
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('注册成功！请登录', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('已成功退出登录', 'info')
    return redirect(url_for('login'))

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if current_user.is_admin():
        return redirect(url_for('admin_dashboard'))
    
    my_registrations = Registration.query.filter_by(user_id=current_user.id).all()
    approved_count = Registration.query.filter_by(user_id=current_user.id, status='已通过').count()
    pending_count = Registration.query.filter_by(user_id=current_user.id, status='待审核').count()
    
    return render_template('student/dashboard.html',
                          my_registrations=my_registrations,
                          approved_count=approved_count,
                          pending_count=pending_count)

@app.route('/student/events')
@login_required
def student_events():
    if current_user.is_admin():
        return redirect(url_for('admin_dashboard'))
    
    today = datetime.now().date()
    
    all_open_events = Event.query.filter_by(status='报名中').all()
    
    available_events = []
    expired_events = []
    
    for event in all_open_events:
        if event.event_date and event.event_date < today:
            expired_events.append(event)
        else:
            available_events.append(event)
    
    my_registrations = {r.event_id: r.status for r in Registration.query.filter_by(user_id=current_user.id).all()}
    
    return render_template('student/events.html',
                          events=available_events,
                          expired_events=expired_events,
                          my_registrations=my_registrations,
                          today=today)

@app.route('/student/register_event/<int:event_id>', methods=['POST'])
@login_required
def register_event(event_id):
    if current_user.is_admin():
        return redirect(url_for('admin_dashboard'))
    
    event = Event.query.get_or_404(event_id)
    
    if event.status != '报名中':
        flash('该项目已截止报名', 'danger')
        return redirect(url_for('student_events'))
    
    today = datetime.now().date()
    if event.event_date and event.event_date < today:
        flash(f'该项目比赛日期（{event.event_date.strftime("%Y-%m-%d")}）已过，无法继续报名', 'danger')
        return redirect(url_for('student_events'))
    
    if event.is_full():
        flash('该项目报名人数已满', 'danger')
        return redirect(url_for('student_events'))
    
    if event.gender != '男女不限' and event.gender != current_user.gender:
        flash(f'该项目仅限{event.gender}生参加', 'danger')
        return redirect(url_for('student_events'))
    
    existing_registration = Registration.query.filter_by(
        user_id=current_user.id,
        event_id=event_id
    ).first()
    
    if existing_registration:
        flash('您已报名该项目', 'warning')
        return redirect(url_for('student_events'))
    
    registration = Registration(
        user_id=current_user.id,
        event_id=event_id,
        status='待审核'
    )
    
    db.session.add(registration)
    db.session.commit()
    
    flash('报名成功，请等待审核', 'success')
    return redirect(url_for('student_events'))

@app.route('/student/cancel_registration/<int:registration_id>', methods=['POST'])
@login_required
def cancel_registration(registration_id):
    if current_user.is_admin():
        return redirect(url_for('admin_dashboard'))
    
    registration = Registration.query.get_or_404(registration_id)
    
    if registration.user_id != current_user.id:
        flash('无权取消此报名', 'danger')
        return redirect(url_for('student_my_registrations'))
    
    if registration.status == '已通过':
        flash('已通过的报名无法取消，请联系管理员', 'danger')
        return redirect(url_for('student_my_registrations'))
    
    db.session.delete(registration)
    db.session.commit()
    
    flash('报名已取消', 'success')
    return redirect(url_for('student_my_registrations'))

@app.route('/student/my_registrations')
@login_required
def student_my_registrations():
    if current_user.is_admin():
        return redirect(url_for('admin_dashboard'))
    
    registrations = Registration.query.filter_by(user_id=current_user.id).order_by(
        Registration.register_time.desc()
    ).all()
    
    return render_template('student/my_registrations.html',
                          registrations=registrations)

@app.route('/student/schedule')
@login_required
def student_schedule():
    if current_user.is_admin():
        return redirect(url_for('admin_dashboard'))
    
    events = Event.query.filter(Event.status != '已结束').order_by(
        Event.event_date, Event.event_time
    ).all()
    
    return render_template('student/schedule.html',
                          events=events)

@app.route('/student/results')
@login_required
def student_results():
    if current_user.is_admin():
        return redirect(url_for('admin_dashboard'))
    
    my_results = db.session.query(Registration, Event, Result).join(
        Event, Registration.event_id == Event.id
    ).outerjoin(
        Result, Registration.id == Result.registration_id
    ).filter(
        Registration.user_id == current_user.id,
        Registration.status == '已通过'
    ).order_by(Event.event_date.desc()).all()
    
    return render_template('student/results.html',
                          my_results=my_results)

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    total_users = User.query.filter_by(role='student').count()
    total_events = Event.query.count()
    pending_registrations = Registration.query.filter_by(status='待审核').count()
    total_results = Result.query.count()
    
    recent_registrations = Registration.query.order_by(
        Registration.register_time.desc()
    ).limit(10).all()
    
    return render_template('admin/dashboard.html',
                          total_users=total_users,
                          total_events=total_events,
                          pending_registrations=pending_registrations,
                          total_results=total_results,
                          recent_registrations=recent_registrations)

@app.route('/admin/events')
@login_required
def admin_events():
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    events = Event.query.order_by(Event.created_at.desc()).all()
    
    return render_template('admin/events.html',
                          events=events)

@app.route('/admin/event/add', methods=['GET', 'POST'])
@login_required
def admin_add_event():
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    if request.method == 'POST':
        event_name = request.form.get('event_name')
        event_type = request.form.get('event_type')
        gender = request.form.get('gender')
        max_participants = request.form.get('max_participants', type=int)
        location = request.form.get('location')
        event_date = request.form.get('event_date')
        event_time = request.form.get('event_time')
        status = request.form.get('status')
        description = request.form.get('description')
        
        event_date_obj = datetime.strptime(event_date, '%Y-%m-%d').date() if event_date else None
        event_time_obj = datetime.strptime(event_time, '%H:%M').time() if event_time else None
        
        event = Event(
            event_name=event_name,
            event_type=event_type,
            gender=gender,
            max_participants=max_participants,
            location=location,
            event_date=event_date_obj,
            event_time=event_time_obj,
            status=status,
            description=description
        )
        
        db.session.add(event)
        db.session.commit()
        
        flash('项目添加成功', 'success')
        return redirect(url_for('admin_events'))
    
    return render_template('admin/event_form.html',
                          event=None,
                          action='add')

@app.route('/admin/event/edit/<int:event_id>', methods=['GET', 'POST'])
@login_required
def admin_edit_event(event_id):
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    event = Event.query.get_or_404(event_id)
    
    if request.method == 'POST':
        event.event_name = request.form.get('event_name')
        event.event_type = request.form.get('event_type')
        event.gender = request.form.get('gender')
        event.max_participants = request.form.get('max_participants', type=int)
        event.location = request.form.get('location')
        
        event_date = request.form.get('event_date')
        event_time = request.form.get('event_time')
        
        if event_date:
            event.event_date = datetime.strptime(event_date, '%Y-%m-%d').date()
        if event_time:
            event.event_time = datetime.strptime(event_time, '%H:%M').time()
        
        event.status = request.form.get('status')
        event.description = request.form.get('description')
        
        db.session.commit()
        
        flash('项目更新成功', 'success')
        return redirect(url_for('admin_events'))
    
    return render_template('admin/event_form.html',
                          event=event,
                          action='edit')

@app.route('/admin/event/delete/<int:event_id>', methods=['POST'])
@login_required
def admin_delete_event(event_id):
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    event = Event.query.get_or_404(event_id)
    
    registration_count = Registration.query.filter_by(event_id=event_id).count()
    
    if registration_count > 0:
        result_count = db.session.query(Result).join(
            Registration, Result.registration_id == Registration.id
        ).filter(Registration.event_id == event_id).count()
        
        flash(
            f'警告：该项目已有 {registration_count} 条报名记录' +
            (f'和 {result_count} 条成绩记录' if result_count > 0 else '') +
            '，删除后这些数据将无法恢复！请先移除相关报名后再删除，或确认要强制删除。',
            'danger'
        )
        return redirect(url_for('admin_events'))
    
    db.session.delete(event)
    db.session.commit()
    
    flash('项目删除成功', 'success')
    return redirect(url_for('admin_events'))

@app.route('/admin/registrations')
@login_required
def admin_registrations():
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    status_filter = request.args.get('status', 'all')
    
    query = db.session.query(Registration, User, Event).join(
        User, Registration.user_id == User.id
    ).join(
        Event, Registration.event_id == Event.id
    )
    
    if status_filter != 'all':
        query = query.filter(Registration.status == status_filter)
    
    registrations = query.order_by(Registration.register_time.desc()).all()
    
    return render_template('admin/registrations.html',
                          registrations=registrations,
                          status_filter=status_filter)

@app.route('/admin/registration/review/<int:registration_id>', methods=['POST'])
@login_required
def admin_review_registration(registration_id):
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    registration = Registration.query.get_or_404(registration_id)
    action = request.form.get('action')
    
    if action == 'approve':
        if registration.event.is_full():
            flash('该项目报名人数已满，无法通过审核', 'danger')
        else:
            registration.status = '已通过'
            registration.review_time = datetime.now()
            registration.reviewed_by = current_user.id
            flash('报名已通过', 'success')
    elif action == 'reject':
        registration.status = '已拒绝'
        registration.review_time = datetime.now()
        registration.reviewed_by = current_user.id
        flash('报名已拒绝', 'info')
    
    db.session.commit()
    return redirect(url_for('admin_registrations'))

@app.route('/admin/results')
@login_required
def admin_results():
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    event_filter = request.args.get('event', 'all')
    
    approved_registrations = db.session.query(Registration, User, Event).join(
        User, Registration.user_id == User.id
    ).join(
        Event, Registration.event_id == Event.id
    ).filter(
        Registration.status == '已通过'
    )
    
    if event_filter != 'all':
        approved_registrations = approved_registrations.filter(Event.id == int(event_filter))
    
    approved_registrations = approved_registrations.order_by(
        Event.event_date, Event.id
    ).all()
    
    events = Event.query.order_by(Event.event_name).all()
    
    return render_template('admin/results.html',
                          approved_registrations=approved_registrations,
                          events=events,
                          event_filter=event_filter)

@app.route('/admin/result/enter/<int:registration_id>', methods=['GET', 'POST'])
@login_required
def admin_enter_result(registration_id):
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    registration = db.session.query(Registration, User, Event).join(
        User, Registration.user_id == User.id
    ).join(
        Event, Registration.event_id == Event.id
    ).filter(Registration.id == registration_id).first()
    
    if not registration:
        flash('报名记录不存在', 'danger')
        return redirect(url_for('admin_results'))
    
    registration_obj, user, event = registration
    
    existing_result = Result.query.filter_by(registration_id=registration_id).first()
    
    if request.method == 'POST':
        score = request.form.get('score', type=float)
        score_text = request.form.get('score_text')
        
        if existing_result:
            existing_result.score = score
            existing_result.score_text = score_text
            existing_result.entered_by = current_user.id
        else:
            new_result = Result(
                registration_id=registration_id,
                score=score,
                score_text=score_text,
                entered_by=current_user.id
            )
            db.session.add(new_result)
        
        db.session.commit()
        
        flash('成绩录入成功', 'success')
        return redirect(url_for('admin_results'))
    
    return render_template('admin/result_form.html',
                          registration=registration_obj,
                          user=user,
                          event=event,
                          result=existing_result)

@app.route('/admin/rankings')
@login_required
def admin_rankings():
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    event_filter = request.args.get('event', 'all')
    
    events = Event.query.order_by(Event.event_name).all()
    
    rankings = []
    if event_filter != 'all':
        event = Event.query.get(int(event_filter))
        if event:
            results = db.session.query(Result, Registration, User).join(
                Registration, Result.registration_id == Registration.id
            ).join(
                User, Registration.user_id == User.id
            ).filter(
                Registration.event_id == int(event_filter)
            ).order_by(Result.rank, Result.score).all()
            
            rankings = {
                'event': event,
                'results': results
            }
    
    return render_template('admin/rankings.html',
                          events=events,
                          event_filter=event_filter,
                          rankings=rankings)

@app.route('/admin/calculate_rankings/<int:event_id>', methods=['POST'])
@login_required
def admin_calculate_rankings(event_id):
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    event = Event.query.get_or_404(event_id)
    
    results = db.session.query(Result, Registration).join(
        Registration, Result.registration_id == Registration.id
    ).filter(
        Registration.event_id == event_id,
        Result.score.isnot(None)
    ).all()
    
    event_type = event.event_type
    
    if event_type == '径赛':
        sorted_results = sorted(results, key=lambda x: x[0].score)
        sort_info = '（时间越短排名越靠前）'
    else:
        sorted_results = sorted(results, key=lambda x: x[0].score, reverse=True)
        sort_info = '（距离/分数越高排名越靠前）'
    
    for rank, (result, registration) in enumerate(sorted_results, 1):
        result.rank = rank
    
    db.session.commit()
    
    flash(f'排名计算完成{sort_info}', 'success')
    return redirect(url_for('admin_rankings', event=event_id))

@app.route('/admin/users')
@login_required
def admin_users():
    if not current_user.is_admin():
        return redirect(url_for('student_dashboard'))
    
    users = User.query.filter_by(role='student').order_by(User.created_at.desc()).all()
    
    return render_template('admin/users.html',
                          users=users)

@app.context_processor
def inject_now():
    return {'now': datetime.now()}

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, host='0.0.0.0', port=5000)
