from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Regexp
class RegistrationForm(FlaskForm):
    fname = StringField('First Name', validators=[DataRequired(),Length(min=2, max=20)])
    lname = StringField('Last Name', validators=[DataRequired(),Length(min=2, max=20)])
    username = StringField('Username', validators=[DataRequired(),Length(min=2, max=20)])
    email = StringField('Email', validators=[DataRequired(),Email()])
    password = PasswordField('Password', validators=[DataRequired(),Regexp('^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{8,}$', message='Password must be at least 8 characters long and contain both letters and numbers.')])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(),EqualTo('password', message='Passwords must match.')])
    submit = SubmitField('Sign Up')


class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired(),Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember = BooleanField('Remember Me')
    submit = SubmitField('Login')