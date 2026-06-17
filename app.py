from functools import wraps
import re

from flask import Flask, flash, redirect, render_template, request, session, url_for
from flask_mysqldb import MySQL
from flask_wtf import CSRFProtect
from MySQLdb import IntegrityError
from MySQLdb.cursors import DictCursor
from werkzeug.security import check_password_hash, generate_password_hash


app = Flask(__name__)
app.config.from_object("config.Config")

mysql = MySQL(app)
csrf = CSRFProtect(app)

PASSWORD_REQUIREMENTS = (
    "Password must be at least 12 characters long with a mix of uppercase, "
    "lowercase, digits, and symbols."
)


def is_valid_password(password):
    if len(password) < 12:
        return False
    if not re.search(r"[a-z]", password):
        return False
    if not re.search(r"[A-Z]", password):
        return False
    if not re.search(r"\d", password):
        return False
    if not re.search(r"\W", password):
        return False
    return True


def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not session.get("logged_in") or not session.get("user_id"):
            flash("Please log in to access that page.", "warning")
            return redirect(url_for("index"))
        return view_func(*args, **kwargs)

    return wrapped_view


def fetch_user_by_email(email):
    cursor = mysql.connection.cursor(DictCursor)
    cursor.execute(
        "SELECT id, username, email, password FROM users WHERE email = %s",
        (email,),
    )
    user = cursor.fetchone()
    cursor.close()
    return user


def fetch_user_by_id(user_id):
    cursor = mysql.connection.cursor(DictCursor)
    cursor.execute(
        "SELECT id, username, email, password FROM users WHERE id = %s",
        (user_id,),
    )
    user = cursor.fetchone()
    cursor.close()
    return user


def store_login_session(user):
    session.clear()
    session["logged_in"] = True
    session["user_id"] = user["id"]
    session["username"] = user["username"]


def create_user(username, email, password):
    peppered_password = password + app.config["PEPPER"]
    hashed_password = generate_password_hash(peppered_password)

    cursor = mysql.connection.cursor()
    try:
        cursor.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s)",
            (username, email, hashed_password),
        )
        mysql.connection.commit()
        user_id = cursor.lastrowid
    except IntegrityError:
        mysql.connection.rollback()
        user_id = None
    finally:
        cursor.close()

    if user_id is None:
        return None

    return {
        "id": user_id,
        "username": username,
        "email": email,
        "password": hashed_password,
    }


def register_user_from_form(success_endpoint):
    username = request.form.get("username", "").strip()
    email = request.form.get("email", "").strip().lower()
    password = request.form.get("password", "")
    confirm_password = request.form.get("confirm_password", "")

    if password != confirm_password:
        flash("Passwords do not match.", "register_error")
        return redirect(url_for(success_endpoint))

    if not is_valid_password(password):
        flash(PASSWORD_REQUIREMENTS, "register_error")
        return redirect(url_for(success_endpoint))

    user = create_user(username, email, password)
    if user is None:
        flash("That email is already registered.", "register_error")
        return redirect(url_for(success_endpoint))

    return user


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        if "login" in request.form:
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")
            user = fetch_user_by_email(email)

            if user and check_password_hash(
                user["password"],
                password + app.config["PEPPER"],
            ):
                store_login_session(user)
                flash("Login successful.", "success")
                return redirect(url_for("home"))

            flash("Invalid email or password.", "login_error")

        elif "register" in request.form:
            user = register_user_from_form("index")
            if isinstance(user, dict):
                store_login_session(user)
                flash("Registration successful.", "success-reg")
                return redirect(url_for("home"))

    return render_template("index.html")


@app.route("/home")
@login_required
def home():
    current_user = fetch_user_by_id(session["user_id"])
    if current_user is None:
        session.clear()
        flash("Please log in again.", "warning")
        return redirect(url_for("index"))

    return render_template(
        "home.html",
        username=current_user["username"],
        current_user=current_user,
    )


@app.route("/registerFromHomepage", methods=["POST"])
@login_required
def registerFromHomepage():
    user = register_user_from_form("home")
    if isinstance(user, dict):
        flash("Registration successful.", "success-reg")
    return redirect(url_for("home"))


@app.route("/about")
@login_required
def about():
    return render_template("about.html", username=session["username"])


@app.route("/members")
@login_required
def members():
    return render_template("member.html", username=session["username"])


@app.route("/help")
@login_required
def help():
    return render_template("help.html", username=session["username"])


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=False)
