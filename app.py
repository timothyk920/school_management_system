from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from datetime import datetime
from functools import wraps
import os

from config import Config
from models import db, Student, Attendance, Admin
from forms import StudentForm, LoginForm
from utils import mail, send_notification

app = Flask(__name__)
app.config.from_object(Config)

# Initialize extensions
db.init_app(app)
mail.init_app(app)

# Login decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'logged_in' not in session:
            flash('Please login to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Create tables and default admin
with app.app_context():
    db.create_all()
    # Create default admin if not exists
    if not Admin.query.filter_by(username=Config.ADMIN_USERNAME).first():
        admin = Admin(username=Config.ADMIN_USERNAME)
        admin.set_password(Config.ADMIN_PASSWORD)
        db.session.add(admin)
        db.session.commit()

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'logged_in' in session:
        return redirect(url_for('dashboard'))
    
    form = LoginForm()
    if form.validate_on_submit():
        admin = Admin.query.filter_by(username=form.username.data).first()
        if admin and admin.check_password(form.password.data):
            session['logged_in'] = True
            session['username'] = form.username.data
            flash('Login successful!', 'success')
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    
    return render_template('login.html', form=form)

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    total_students = Student.query.count()
    today = datetime.now().date()
    today_attendance = Attendance.query.filter_by(date=today).count()
    present_today = Attendance.query.filter_by(date=today).filter(Attendance.entry_time.isnot(None)).count()
    absent_today = total_students - present_today
    
    recent_attendances = Attendance.query.order_by(Attendance.entry_time.desc()).limit(10).all()
    
    return render_template('dashboard.html', 
                         total_students=total_students,
                         today_attendance=today_attendance,
                         present_today=present_today,
                         absent_today=absent_today,
                         recent_attendances=recent_attendances)

@app.route('/students')
@login_required
def student_records():
    students = Student.query.all()
    return render_template('student_records.html', students=students)

@app.route('/add_student', methods=['GET', 'POST'])
@login_required
def add_student():
    form = StudentForm()
    if form.validate_on_submit():
        student = Student(
            parent_fullname=form.parent_fullname.data,
            parent_email=form.parent_email.data,
            parent_phone=form.parent_phone.data,
            relationship=form.relationship.data,
            child_fullname=form.child_fullname.data,
            child_age=form.child_age.data,
            child_class=form.child_class.data,
            stream=form.stream.data
        )
        db.session.add(student)
        db.session.commit()
        flash('Student registered successfully!', 'success')
        return redirect(url_for('student_records'))
    
    return render_template('add_student.html', form=form)

@app.route('/edit_student/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_student(id):
    student = Student.query.get_or_404(id)
    form = StudentForm(obj=student)
    
    if form.validate_on_submit():
        student.parent_fullname = form.parent_fullname.data
        student.parent_email = form.parent_email.data
        student.parent_phone = form.parent_phone.data
        student.relationship = form.relationship.data
        student.child_fullname = form.child_fullname.data
        student.child_age = form.child_age.data
        student.child_class = form.child_class.data
        student.stream = form.stream.data
        
        db.session.commit()
        flash('Student updated successfully!', 'success')
        return redirect(url_for('student_records'))
    
    return render_template('edit_student.html', form=form, student=student)

@app.route('/delete_student/<int:id>')
@login_required
def delete_student(id):
    student = Student.query.get_or_404(id)
    db.session.delete(student)
    db.session.commit()
    flash('Student deleted successfully!', 'success')
    return redirect(url_for('student_records'))

@app.route('/record_entry_exit/<int:student_id>', methods=['GET', 'POST'])
@login_required
def record_entry_exit(student_id):
    student = Student.query.get_or_404(student_id)
    today = datetime.now().date()
    
    # Check if attendance record exists for today
    attendance = Attendance.query.filter_by(student_id=student_id, date=today).first()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'entry':
            if not attendance:
                attendance = Attendance(student_id=student_id, entry_time=datetime.now())
                db.session.add(attendance)
                db.session.commit()
                
                # Send notification
                send_notification(app, student.parent_email, student.child_fullname, 
                                'Entry', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                
                flash(f'Entry recorded for {student.child_fullname}', 'success')
            else:
                flash('Entry already recorded for today!', 'warning')
                
        elif action == 'exit':
            if attendance and not attendance.exit_time:
                attendance.exit_time = datetime.now()
                db.session.commit()
                
                # Send notification
                send_notification(app, student.parent_email, student.child_fullname, 
                                'Exit', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                
                flash(f'Exit recorded for {student.child_fullname}', 'success')
            elif attendance and attendance.exit_time:
                flash('Exit already recorded for today!', 'warning')
            else:
                flash('Please record entry first before exit!', 'warning')
        
        return redirect(url_for('record_entry_exit', student_id=student_id))
    
    return render_template('record_entry_exit.html', student=student, attendance=attendance)

@app.route('/attendance_logs')
@login_required
def attendance_logs():
    attendances = Attendance.query.order_by(Attendance.date.desc(), Attendance.entry_time.desc()).all()
    return render_template('attendance_logs.html', attendances=attendances)

@app.route('/search')
@login_required
def search():
    query = request.args.get('q', '')
    if query:
        students = Student.query.filter(
            db.or_(
                Student.child_fullname.ilike(f'%{query}%'),
                Student.parent_fullname.ilike(f'%{query}%'),
                Student.parent_email.ilike(f'%{query}%')
            )
        ).all()
    else:
        students = []
    
    return render_template('student_records.html', students=students, search_query=query)

@app.route('/export_report')
@login_required
def export_report():
    import csv
    from flask import Response
    
    attendances = Attendance.query.order_by(Attendance.date.desc()).all()
    
    output = []
    output.append(['Date', 'Student Name', 'Class', 'Stream', 'Entry Time', 'Exit Time', 'Status'])
    
    for att in attendances:
        output.append([
            att.date.strftime('%Y-%m-%d'),
            att.student.child_fullname,
            att.student.child_class,
            att.student.stream,
            att.entry_time.strftime('%H:%M:%S') if att.entry_time else 'Not recorded',
            att.exit_time.strftime('%H:%M:%S') if att.exit_time else 'Not recorded',
            'Present' if att.entry_time else 'Absent'
        ])
    
    csv_output = '\n'.join([','.join(row) for row in output])
    
    return Response(
        csv_output,
        mimetype='text/csv',
        headers={'Content-Disposition': 'attachment;filename=attendance_report.csv'}
    )

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)