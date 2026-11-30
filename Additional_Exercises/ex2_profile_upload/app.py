
# Step 1: Import necessary libraries and modules
import os

from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import (
    LoginManager, login_user, login_required,
    logout_user, current_user
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

# Step 2: Import forms and models
from forms import RegisterForm, LoginForm, ProfileForm
from models import db, User, Student

# Step 3: Initialize Flask application
app = Flask(__name__, instance_relative_config=True)

# Step 4: Configuration
app.config['SECRET_KEY'] = 'my-secret-key'

app.config['SQLALCHEMY_DATABASE_URI'] = (
    'sqlite:///' + os.path.join(app.instance_path, 'app.db')
)

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Profile upload configuration
app.config['UPLOAD_FOLDER'] = os.path.join(
    app.static_folder, 'uploads'
)

app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024  # 2 MB limit

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png'}
ALLOWED_MIME_TYPES = {'image/jpeg', 'image/png'}

# Create upload directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)


# Step 5: Initialize database and login manager
db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'


# Step 6: User loader
@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


# Step 7: Define application routes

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

        user = User(
            email=form.email.data,
            password=generate_password_hash(form.password.data)
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration successful!")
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
            flash("Logged in successfully.")
            return redirect(url_for('profile'))

        flash("Invalid email or password.")

    return render_template('login.html', form=form)


# Logout
@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been logged out.")
    return redirect(url_for('home'))


# Students page (preserved from original application)
@app.route('/students')
@login_required
def students():
    student_list = Student.query.all()
    return render_template('students.html', students=student_list)


# Add student
@app.route('/add-student', methods=['POST'])
@login_required
def add_student():
    name = request.form['name']
    email = request.form['email']

    student = Student(
        full_name=name,
        email=email
    )

    db.session.add(student)
    db.session.commit()

    return redirect(url_for('students'))


# Delete student
@app.route('/delete-student/<int:id>')
@login_required
def delete_student(id):
    student = db.get_or_404(Student, id)

    db.session.delete(student)
    db.session.commit()

    return redirect(url_for('students'))


# Step 8: Profile Management with Image Upload
@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():

    form = ProfileForm()

    # The current user can only edit their own profile
    user = current_user._get_current_object()

    if form.validate_on_submit():

        user.display_name = form.display_name.data.strip()

        uploaded_file = form.image.data

        if uploaded_file and uploaded_file.filename:

            original_filename = uploaded_file.filename

            extension = (
                original_filename.rsplit('.', 1)[-1].lower()
                if '.' in original_filename else ''
            )

            # Check extension and MIME type
            if (
                extension not in ALLOWED_EXTENSIONS
                or uploaded_file.mimetype not in ALLOWED_MIME_TYPES
            ):
                flash(
                    "Invalid file. Only JPG, JPEG and PNG images are allowed."
                )
                return redirect(url_for('profile'))

            # Generate a secure filename
            safe_filename = secure_filename(original_filename)

            if not safe_filename:
                flash("Invalid image filename.")
                return redirect(url_for('profile'))

            filename = f"user{user.id}_{safe_filename}"

            # Save image inside static/uploads
            upload_path = os.path.join(
                app.config['UPLOAD_FOLDER'],
                filename
            )

            uploaded_file.save(upload_path)

            user.image_filename = filename

        db.session.commit()

        flash("Profile updated successfully!")
        return redirect(url_for('profile'))

    # Display existing name when opening the profile page
    if request.method == 'GET':
        form.display_name.data = user.display_name or ''

    return render_template(
        'profile.html',
        form=form,
        user=user
    )


# Step 9: Run application and initialize database
if __name__ == '__main__':

    os.makedirs(app.instance_path, exist_ok=True)

    with app.app_context():
        db.create_all()

    app.run(debug=True, port=5002)
