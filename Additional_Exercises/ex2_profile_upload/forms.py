
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed

from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import InputRequired, Email, Length, Optional


class RegisterForm(FlaskForm):
    email = StringField(
        'Email',
        validators=[InputRequired(), Email()]
    )

    password = PasswordField(
        'Password',
        validators=[InputRequired(), Length(min=4)]
    )

    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    email = StringField(
        'Email',
        validators=[InputRequired(), Email()]
    )

    password = PasswordField(
        'Password',
        validators=[InputRequired()]
    )

    submit = SubmitField('Login')


# New form for Exercise 2
class ProfileForm(FlaskForm):
    display_name = StringField(
        'Display name',
        validators=[InputRequired(), Length(max=50)]
    )

    image = FileField(
        'Profile picture',
        validators=[
            Optional(),
            FileAllowed(
                ['jpg', 'jpeg', 'png'],
                'Images only (.jpg, .jpeg, .png)!'
            )
        ]
    )

    submit = SubmitField('Save Profile')
