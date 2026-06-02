from flask import flash

from flask_login import current_user
from flask_wtf import FlaskForm
from wtforms import BooleanField, PasswordField, StringField, SubmitField, FileField, TextAreaField
from flask_wtf.file import FileAllowed
from flask_ckeditor import CKEditorField
from wtforms_sqlalchemy.fields import QuerySelectField
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    Regexp,
    ValidationError,
)
from corsat.models import Course, User


class RegistrationForm(FlaskForm):
    fname = StringField(
        "First Name", validators=[DataRequired(), Length(min=2, max=20)]
    )
    lname = StringField("Last Name", validators=[DataRequired(), Length(min=2, max=20)])
    username = StringField(
        "Username", validators=[DataRequired(), Length(min=2, max=20)]
    )
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField(
        "Password",
        validators=[
            DataRequired(),
            Regexp(
                "^(?=.*[A-Za-z])(?=.*\d)[A-Za-z\d]{8,}$",
                message="Password must be at least 8 characters long and contain both letters and numbers.",
            ),
        ],
    )
    confirm_password = PasswordField(
        "Confirm Password",
        validators=[
            DataRequired(),
            EqualTo("password", message="Passwords must match."),
        ],
    )
    submit = SubmitField("Sign Up")

    def validate_username(self, username):
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError(
                "That username is taken. Please choose a different one."
            )

    def validate_email(self, email):
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError("That email is taken. Please choose a different one.")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    remember = BooleanField("Remember Me")
    submit = SubmitField("Login")


class UpdateProfileForm(FlaskForm):
    username = StringField(
        "username", validators=[DataRequired(), Length(min=3, max=20)]
    )
    email = StringField("email", validators=[DataRequired(), Email()])
    bio = TextAreaField("bio")
    picture = FileField(
        "update profile picture", validators=[FileAllowed(["jpg", "png"])]
    )
    submit = SubmitField("update")

    def validate_username(self, username):
        if username.data != current_user.username:
            user = User.query.filter_by(username=username.data).first()
            if user:
                raise ValidationError(
                    "That username is taken. Please choose a different one."
                )

    def validate_email(self, email):
        if email.data != current_user.email:
            user = User.query.filter_by(email=email.data).first()
            if user:
                raise ValidationError(
                    "That email is taken. Please choose a different one."
                )
            
def choice_query():
    return Course.query.all() 
              
class NewLessonForm(FlaskForm):
    course = QuerySelectField("course",query_factory=choice_query, validators=[DataRequired()], get_label="title")
    title = StringField("lesson title", validators=[DataRequired(), Length(min=3, max=100)])
    slug = StringField("lesson slug", validators=[DataRequired(), Length(min=3, max=32)], render_kw={"placeholder": "a unique identifier for the lesson, used in the URL"})
    content = CKEditorField("content", validators=[DataRequired()], render_kw={"placeholder": "the content of the lesson, supports markdown", "rows": 30})
    thumbnail = FileField("lesson thumbnail", validators=[DataRequired(), FileAllowed(["jpg", "png"])])
    submit = SubmitField("create")


class NewCourseForm(FlaskForm):
    title = StringField("course title", validators=[DataRequired(), Length(min=3, max=20)])
    description = TextAreaField("course description", validators=[DataRequired(), Length(min=10, max=260)])
    icon = FileField("course icon", validators=[DataRequired(), FileAllowed(["jpg", "png"])])
    submit = SubmitField("create")
    def validate_title(self, title):
        course = Course.query.filter_by(title=title.data).first()
        if course:
            raise ValidationError(
                "That course title is taken. Please choose a different one."
            )


class UpdatelessonForm(NewLessonForm):
    thumbnail = FileField("Thumbnail", validators=[FileAllowed(["jpg", "png"])])
    submit = SubmitField("Update")
    
    