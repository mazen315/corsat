import secrets
from tkinter import Image
from PIL import Image
import os
from flask_login import login_required, login_user, logout_user, current_user

from corsat.models import User, Lesson, Course
from flask import flash, render_template, request, url_for, redirect,session, abort
from corsat.forms import NewCourseForm, NewLessonForm, RegistrationForm, LoginForm, UpdateProfileForm,UpdatelessonForm
from corsat import app, db, bcrypt

teacher_emails = [
    "adel@gmail.com",
    "ahmed@gmail.com",
    "youssef@gmail.com",
    "mohamed@gmail.com",
    "sara@gmail.com",
]

def get_previous_next_lesson(lesson):
    course = lesson.course_name
    for lsn in course.lessons:
        if lsn.title == lesson.title:
            index = course.lessons.index(lsn)
            previous_lesson = course.lessons[index - 1] if index > 0 else None
            next_lesson = (
                course.lessons[index + 1] if index < len(course.lessons) - 1 else None
            )
            break
    return previous_lesson, next_lesson
def save_picture(
    form_picture,
    path,
    output_size=None,
):
    random_hex = secrets.token_hex(8)
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_name = random_hex + f_ext
    picture_path = os.path.join(app.root_path, path, picture_name)
    i = Image.open(form_picture)
    if output_size:
        i.thumbnail(output_size)
    i.save(picture_path)
    return picture_name

def delete_picture(picture_name, path):
    picture_path = os.path.join(app.root_path, path, picture_name)
    try:
        os.remove(picture_path)
    except:
        pass


@app.route("/")
@app.route("/home")
def home():
    lessons=Lesson.query.all()
    courses=Course.query.all()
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
            picture_file = save_picture(profile_form.picture.data, "static/user_pics", output_size=(125, 125))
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
    if current_user.email not in teacher_emails:
        flash("You do not have permission to access this page.", "error")
        return redirect(url_for("home"))
    new_lesson_form = NewLessonForm()
    new_course_form = NewCourseForm()
    form = ''
    flag = session.pop('flag', False)
    if "slug" in request.form:
        form = 'new_lesson_form'
    elif "description" in request.form:
        form = 'new_course_form'
    
    if form == 'new_lesson_form' and new_lesson_form.validate_on_submit():
        if new_lesson_form.thumbnail.data:
            picture_file = save_picture(new_lesson_form.thumbnail.data, "static/lesson_thumbnails")

        lesson_slug = str(new_lesson_form.slug.data).replace(" ", "-").lower()
        course = new_lesson_form.course.data
        lesson = Lesson(
            title=new_lesson_form.title.data,
            content=new_lesson_form.content.data,
            slug=lesson_slug,
            author=current_user,
            course_name=course,
            thumbnail=picture_file
        )
        db.session.add(lesson)
        db.session.commit()
        flash("Lesson created successfully!", "success")
        return redirect(url_for("dashboard"))
    elif form == 'new_course_form' and new_course_form.validate_on_submit():
        if new_course_form.icon.data:
            picture_file = save_picture(new_course_form.icon.data, "static/course_icons", output_size=(125, 125))

        course_title = str(new_course_form.title.data).replace(" ", "-").lower()
        course = Course(
            title=course_title,
            description=new_course_form.description.data,
            icon=picture_file
        )
        db.session.add(course)
        db.session.commit()
        session['flag'] = True
        flash("Course created successfully!", "success")
        return redirect(url_for("dashboard"))
    modal=None if flag else 'newCourse'
    return render_template(
        "new_lesson.html",
        title="New Lesson",
        active_tab="new_lesson",
        new_lesson_form=new_lesson_form,
        new_course_form=new_course_form,
        modal=modal
    )
    
@app.route("/<string:course>/<string:lesson_slug>") 
def lesson(course, lesson_slug):
    lesson = Lesson.query.filter_by(slug=lesson_slug).first_or_404()
    if lesson:
        previous_lesson, next_lesson = get_previous_next_lesson(lesson)
    return render_template("lesson_view.html", title=lesson.title, lesson=lesson, previous_lesson=previous_lesson, next_lesson=next_lesson)

@app.route("/<string:course_title>")
def course(course_title):
    course = Course.query.filter_by(title=course_title).first_or_404()
    return render_template("course.html", title=course.title, course=course)
@app.route("/courses")
def courses():
    courses = Course.query.all()
    return render_template("courses.html", title="Courses", segmant="Courses", courses=courses)



@app.route("/start_learning")
def start_learning():
    lessons=Lesson.query.all()
    courses=Course.query.all()
    return render_template(
        
        "start_learning.html", lessons=lessons, title="Start Learning", courses=courses, segmant="Learning"
    )



@app.route("/dashboard/user_lessons")
@login_required 
def user_lessons():
    return render_template("user_lessons.html", title="My Lessons", active_tab="user_lessons")



    
@app.route("/<string:course>/<string:lesson_slug>/update", methods=['GET','POST']) 
def update_lesson(course, lesson_slug):
    
    
    lesson = Lesson.query.filter_by(slug=lesson_slug).first_or_404()
    if lesson:
        previous_lesson, next_lesson = get_previous_next_lesson(lesson)

    if lesson.author != current_user:
        flash("You do not have permission to access this page.", "error")
        abort(403)
    form = UpdatelessonForm() 
    if form.validate_on_submit():
        lesson.course_name = form.course.data
        lesson.title = form.title.data
        lesson.slug = str(form.slug.data).replace(" ", "-")
        lesson.content = form.content.data
        if form.thumbnail.data:
            delete_picture(lesson.thumbnail, "static/lesson_thumbnails")
            new_picture = save_picture(form.thumbnail.data, "static/lesson_thumbnails")
            lesson.thumbnail = new_picture
        db.session.commit()
        flash("Your lesson has been updated!", "success")
        return redirect(
            url_for("lesson", lesson_slug=lesson.slug, course=lesson.course_name.title)
        )
    elif request.method == "GET":
        form.course.data = lesson.course_name.title
        form.title.data = lesson.title
        form.slug.data = lesson.slug
        form.content.data = lesson.content
    return render_template(
        "update_lesson.html",
        title="Update | " + lesson.title,
        lesson=lesson,
        previous_lesson=previous_lesson,
        next_lesson=next_lesson,
        form=form,
    )   











@app.route("/lesson/<lesson_id>/delete", methods=["POST"])
def delete_lesson(lesson_id):
    lesson = Lesson.query.get_or_404(lesson_id)
    if lesson.author != current_user:
        abort(403)
    db.session.delete(lesson)
    db.session.commit()
    flash("Your lesson has been deleted!", "success")
    return redirect(url_for("user_lessons"))













@app.context_processor
def inject_global_variables():
    return dict(teacher_emails=teacher_emails)
