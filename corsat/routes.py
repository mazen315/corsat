import secrets
from tkinter import Image
from PIL import Image
import os
from flask_login import login_required, login_user, logout_user, current_user
from flask_modals import render_template_modal
from corsat.models import User, Lesson, Course
from flask import flash, render_template, request, url_for, redirect,session
from corsat.forms import NewCourseForm, NewLessonForm, RegistrationForm, LoginForm, UpdateProfileForm
from corsat import app, db, bcrypt

teacher_emails = [
    "adel@gmail.com",
    "ahmed@gmail.com",
    "youssef@gmail.com",
    "mohamed@gmail.com",
    "sara@gmail.com",
]


def save_picture(
    form_picture,
):
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_name = random_hex + f_ext
    picture_path = os.path.join(app.root_path, "static/user_pics", picture_name)
    i = Image.open(form_picture)
    i.thumbnail((125, 125))
    i.save(picture_path)
    return picture_name


lessons = [
    {
        "title": "Request Library Course",
        "course": "Python",
        "author": "Omar",
        "thumbnail": "lesson_thumbnail.jpg",
    },
    {
        "title": "Request Library Course",
        "course": "Python",
        "author": "Omar",
        "thumbnail": "lesson_thumbnail.jpg",
    },
    {
        "title": "Request Library Course",
        "course": "flask",
        "author": "Omar",
        "thumbnail": "lesson_thumbnail.jpg",
    },
    {
        "title": "Request Library Course",
        "course": "Python",
        "author": "Omar",
        "thumbnail": "lesson_thumbnail.jpg",
    },
    {
        "title": "Request Library Course",
        "course": "Python",
        "author": "Omar",
        "thumbnail": "lesson_thumbnail.jpg",
    },
    {
        "title": "Request Library Course",
        "course": "Python",
        "author": "Omar",
        "thumbnail": "lesson_thumbnail.jpg",
    },
]

courses = [
    {
        "name": "Python",
        "icon": "python.svg",
        "description": "Lorem ipsum dolor sit amet consectetur adipisicing elit. Neque quidem nihil dolor officiis at magni!",
    },
    {
        "name": "Data Analysis",
        "icon": "analysis.png",
        "description": "Lorem ipsum dolor sit amet consectetur adipisicing elit. Neque quidem nihil dolor officiis at magni!",
    },
    {
        "name": "Machine Learning",
        "icon": "machine-learning.png",
        "description": "Lorem ipsum dolor sit amet consectetur adipisicing elit. Neque quidem nihil dolor officiis at magni!",
    },
    {
        "name": "Web Design",
        "icon": "web.png",
        "description": "Lorem ipsum dolor sit amet consectetur adipisicing elit. Neque quidem nihil dolor officiis at magni!",
    },
    {
        "name": "Blockchain",
        "icon": "blockchain.png",
        "description": "Lorem ipsum dolor sit amet consectetur adipisicing elit. Neque quidem nihil dolor officiis at magni!",
    },
    {
        "name": "Tips & Tricks",
        "icon": "idea.png",
        "description": "Lorem ipsum dolor sit amet consectetur adipisicing elit. Neque quidem nihil dolor officiis at magni!",
    },
]


@app.route("/")
@app.route("/home")
def home():
    return render_template(
        "home.html", lessons=lessons, title="Home", courses=courses, segmant="Home"
    )


@app.route("/about")
def about():
    return render_template("about.html", title="About", segmant="About")


@app.route("/register", methods=["GET", "POST"])
def register():
    form = RegistrationForm()
    if current_user.is_authenticated:
        return redirect(url_for("home"))
    if form.validate_on_submit():
        hashed_password = bcrypt.generate_password_hash(form.password.data).decode(
            "utf-8"
        )
        user = User(
            fname=form.fname.data,
            lname=form.lname.data,
            username=form.username.data,
            email=form.email.data,
            password=hashed_password,
        )
        db.session.add(user)
        db.session.commit()
        flash(f"Account created for {form.username.data}!", "success")
        return redirect(url_for("login"))
    return render_template("register.html", title="Register", form=form)


@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if current_user.is_authenticated:
        return redirect(url_for("home"))
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and bcrypt.check_password_hash(user.password, form.password.data):
            login_user(user, remember=form.remember.data)
            next_page = request.args.get("next")
            flash("You have been logged in!", "success")
            return redirect(next_page) if next_page else redirect(url_for("home"))
        else:
            flash("Login Unsuccessful. Please check email and password", "error")
            return redirect(url_for("login"))

    return render_template("login.html", title="Login", form=form)


@app.route("/logout")
def logout():
    logout_user()
    flash("You have been logged out!", "success")
    return redirect(url_for("home"))


@app.route("/dashboard", methods=["GET"])
@login_required
def dashboard():
    return render_template("dashboard.html", title="Dashboard", active_tab="profile")


@app.route("/dashboard/profile", methods=["GET", "POST"])
@login_required
def profile():
    profile_form = UpdateProfileForm()
    if profile_form.validate_on_submit():
        if profile_form.picture.data:
            picture_file = save_picture(profile_form.picture.data)
            current_user.image_file = picture_file
        current_user.username = profile_form.username.data
        current_user.email = profile_form.email.data
        db.session.commit()
        flash("Your account has been updated!", "success")
        return redirect(url_for("dashboard"))
    elif request.method == "GET":
        profile_form.username.data = current_user.username
        profile_form.email.data = current_user.email
        profile_form.bio.data = current_user.bio

    image_file = url_for("static", filename="user_pics/" + current_user.image_file)

    return render_template(
        "profile.html",
        title="Profile",
        active_tab="profile",
        profile_form=profile_form,
        image_file=image_file,
    )


@app.route("/dashboard/new_lesson", methods=["GET", "POST"])
@login_required
def new_lesson():
    new_lesson_form = NewLessonForm()
    new_course_form = NewCourseForm()
    form = ''
    flag = session.pop('flag', False)
    if "slug" in request.form:
        form = 'new_lesson_form'
    elif "description" in request.form:
        form = 'new_course_form'
    
    if form == 'new_course_form' and new_course_form.validate_on_submit():
        course = new_lesson_form.course.data
        lesson = Lesson(
            title=new_lesson_form.title.data,
            content=new_lesson_form.content.data,
            slug=new_lesson_form.slug.data,
            author=current_user,
            course_name=course,
        )
        db.session.add(lesson)
        db.session.commit()
        flash("Lesson created successfully!", "success")
        return redirect(url_for("dashboard"))
    elif form == 'new_course_form' and new_course_form.validate_on_submit():
        course = Course(
            title=new_course_form.title.data,
            description=new_course_form.description.data,
        )
        db.session.add(course)
        db.session.commit()
        session['flag'] = True
        flash("Course created successfully!", "success")
        return redirect(url_for("dashboard"))
    modal=None if flag else 'newCourse'
    return render_template_modal(
        "new_lesson.html",
        title="New Lesson",
        active_tab="new_lesson",
        new_lesson_form=new_lesson_form,
        new_course_form=new_course_form,
        modal=modal
    )
    

@app.context_processor
def inject_global_variables():
    return dict(teacher_emails=teacher_emails)
