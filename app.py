from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
import re
from flask_app import app, db
from flask_app.models import User, Task
from datetime import datetime, timezone, timedelta

JST = timezone(timedelta(hours=9))

@app.route('/')
def index():
    return render_template('home.html')

@app.route('/greet')
def greet():
    return render_template('greet.html')

@app.route('/create-user', methods=['GET', 'POST'])
def create_user():
    username = request.form.get('username')
    email = request.form.get('email')
    password1 = request.form.get('password1')
    password2 = request.form.get('password2')

    email_pattern = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    if request.method == 'POST':
        if username == '' or email == '' or password1 == '' or password2 == '':
            flash('空のフォームがあります', 'danger')
            return render_template('signup.html')
        elif not re.match(email_pattern, email):
            flash('正規のメールアドレスではありません', 'danger')
            return render_template('signup.html')
        elif password1 != password2:
            flash('2つのパスワードが異なります', 'danger')
            return render_template('signup.html')
        else:
            existing_username = User.query.filter_by(username=username).first()
            existing_email = User.query.filter_by(email=email).first()
            if existing_username:
                flash('既にユーザー名が登録されています', 'danger')
                return render_template('signup.html')
            elif existing_email:
                flash('既にメールアドレスが登録されています', 'danger')
                return render_template('signup.html')
            else:
                new_user = User()
                new_user.set_user(username=username, email=email, password=password1)
                db.session.add(new_user)
                db.session.commit()

                flash('ユーザー登録に成功しました', 'success')
            return redirect(url_for('login'))
    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
    
        if email == '' or password == '':
            flash('空のフォームがあります', 'danger')
            return render_template('login.html')

        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)

            next = request.args.get('next')

            if not next or url_parse(next).netloc != '':
                next = url_for('show_tasks')

            return redirect(next)

    return render_template('login.html')

@app.route('/logout', methods=['POST'])
@login_required
def logout():
    logout_user()
    return render_template('login.html')
            

@app.route('/show-tasks', defaults={'page': 1}, methods=['GET'])
@app.route('/show_tasks/page/<int:page>')
@login_required
def show_tasks(page):
    now = datetime.utcnow()
    tomorrow = now + timedelta(hours=24)
    tasks = Task.query.filter(
            Task.user_id == current_user.get_id(),
            Task.is_done == False,
            Task.end_time.between(now, tomorrow)
    ).order_by(Task.end_time).paginate(page=page, per_page=1)
    return render_template('tasks-list.html', tasks=tasks)

@app.route('/create_task', methods=['GET', 'POST'])
@login_required
def create_task():
    if request.method == 'POST':
        title = request.form.get('title')
        endtime_str = request.form.get('endtime')
        detail = request.form.get('detail')
        if title == '' or endtime_str == '' or detail == '':
            flash('空のフォームがあります', 'danger')
            return render_template('create-task.html')
        elif len(title) > 64 or len(detail) > 128:
            flash('文字数オーバーです', 'danger')
            return render_template('create-task.html')
        else:
            end_time_jst = datetime.strptime(endtime_str, '%Y-%m-%dT%H:%M').replace(tzinfo=JST)
            end_time = end_time_jst.astimezone(timezone.utc)

            new_task = Task(title=title, end_time=end_time, detail=detail, user_id=current_user.get_id())
            
            db.session.add(new_task)
            db.session.commit()

            return redirect(url_for('show_tasks'))
    return render_template('create-task.html')

@app.template_filter('to_jst')
def to_jst(datetime):
    return datetime.astimezone(JST).strftime('%Y-%m-%dT%H:%M')

@app.route('/delete_task/<id>', methods=['POST'])
def delete_task(id):
    task = Task.query.get(id)
    db.session.delete(task)
    db.session.commit()

    return redirect(url_for('show_tasks'))

@app.route('/update_task/<id>', methods=['GET', 'POST'])
@login_required
def update_task(id):
    task = Task.query.get(id)
    if request.method == 'GET':
        return render_template('update-task.html', task=task)
    else:
        update_title = request.form.get('title')
        update_endtime_str = request.form.get('endtime')
        update_detail = request.form.get('detail')

        if update_title == '' or update_endtime_str == '' or  update_detail == '':
            flash('空のフォームがあります', 'danger')
            return render_template('update-task.html', task=task)
        elif len(update_title) > 64 or len(update_detail) > 128:
            flash('文字数オーバーです', 'danger')
            return render_template('create-task.html')
        else:
            update_end_time_jst = datetime.strptime(update_endtime_str, '%Y-%m-%dT%H:%M').replace(tzinfo=JST)
            update_end_time = update_end_time_jst.astimezone(timezone.utc)

            task.title=update_title
            task.end_time=update_end_time
            task.detail=update_detail
            
            db.session.commit()
            
            return redirect(url_for('show_tasks'))

@app.route ('/is_done_task/<id>', methods=['POST'])
@login_required
def is_done(id):
    task = Task.query.get(id)
    task.is_done = True

    db.session.commit()

    return redirect(url_for('show_tasks'))

@app.route('/tasks/done', methods=['GET'])
@login_required
def tasks_done():
    tasks = Task.query.filter(Task.user_id == current_user.get_id(), Task.is_done == True).order_by(Task.end_time).all()
    done_count = len(tasks)
    latest_done_tasks = tasks[:5]
    return render_template('tasks-done.html', tasks=tasks, done_count=done_count)

@app.route('/tasks/undone', defaults={'page': 1}, methods=['GET'])
@app.route('/tasks/undone/page/<int:page>')
@login_required
def tasks_undone(page):
    now = datetime.utcnow()
    tasks = Task.query.filter(
            Task.user_id == current_user.get_id(),
            Task.is_done == False,
            Task.end_time >= now
            ).order_by(Task.end_time).paginate(page=page, per_page=2)
    return render_template('tasks-undone.html', tasks=tasks)

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0')
