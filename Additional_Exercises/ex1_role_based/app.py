
# Step 1: Import necessary libraries and modules
import os
from functools import wraps

from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import (
    LoginManager, login_user, login_required,
    logout_user, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError

# Step 2: Import forms and models
from forms import RegisterForm, LoginForm
from models import db, User, Student

# Step 3: Initialize Flask application
app = Flask(__name__, instance_relative_config=True)

# Step 4: Configuration
app.config['SECRET_KEY'] = 'my-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = (
    'sqlite:///' + os.path.join(app.instance_path, 'app.db')
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Step 5: Initialize database and login manager
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Step 6: User loader
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Step 7: Admin access decorator
def admin_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated:
            return login_manager.unauthorized()

        if current_user.role != 'admin':
            flash("Permission denied: admin access only.")
            return redirect(url_for('students'))

        return view(*args, **kwargs)

    return wrapper


# Step 8: Define application routes

@app.route('/')
def home():
    return render_template(
        'home.html',
        name="John Ernest Rojas",
        section="BSECE - 1A"
    )


@app.route('/about')
def about():
    return render_template('about.html')


@app.route('/contact')
def contact():
    return render_template('contact.html')


# Registration
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()

    if form.validate_on_submit():

        existing_user = User.query.filter_by(
            email=form.email.data
        ).first()

        if existing_user:
            flash("Email already registered.")
            return redirect(url_for('register'))

        # First registered account becomes admin
        # All succeeding accounts become viewers
        role = 'admin' if User.query.count() == 0 else 'viewer'

        user = User(
            email=form.email.data,
            password=generate_password_hash(form.password.data),
            role=role
        )

        db.session.add(user)
        db.session.commit()

        flash(f"Registration successful! Your role: {role}.")
        return redirect(url_for('login'))

    return render_template('register.html', form=form)


# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()

    if form.validate_on_submit():

        user = User.query.filter_by(
            email=form.email.data
        ).first()

        if user and check_password_hash(
            user.password, form.password.data
        ):
            login_user(user)
            flash(f"Logged in successfully as {user.role}.")
            return redirect(url_for('students'))

        flash("Invalid email or password.")

    return render_template('login.html', form=form)


# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('home'))


# Display students
@app.route('/students')
@login_required
def students():
    student_list = Student.query.order_by(
        Student.full_name
    ).all()

    return render_template(
        'students.html',
        students=student_list
    )


# Add student - ADMIN ONLY
@app.route('/add-student', methods=['POST'])
@login_required
@admin_required
def add_student():

    name = request.form.get('name', '').strip()
    email = request.form.get('email', '').strip()

    if not name or not email:
        flash("Please fill in all student details.")
        return redirect(url_for('students'))

    try:
        student = Student(
            full_name=name,
            email=email
        )

        db.session.add(student)
        db.session.commit()

        flash("Student added successfully!")

    except IntegrityError:
        db.session.rollback()
        flash("A student with that email already exists.")

    return redirect(url_for('students'))


# Delete student - ADMIN ONLY
@app.route('/delete-student/<int:id>')
@login_required
@admin_required
def delete_student(id):

    student = db.get_or_404(Student, id)

    db.session.delete(student)
    db.session.commit()

    flash("Student deleted successfully!")

    return redirect(url_for('students'))


# Step 9: Create database and run application
if __name__ == '__main__':

    os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        db.create_all()

    app.run(debug=True, port=5001)