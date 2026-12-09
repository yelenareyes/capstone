"""Flask application for the Hawaiʻi Internship Tracker."""

import os
from functools import wraps

from dotenv import load_dotenv
from flask import (
    Flask,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

import helpers


load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "change-this-secret-key")


# Search pages users can open when they want to find more internships.
SEARCH_LINKS = [
    {
        "name": "Handshake",
        "url": "https://uh.joinhandshake.com/",
    },
    {
        "name": "LinkedIn",
        "url": "https://www.linkedin.com/jobs/search/?keywords=business%20intern&location=Hawaii",
    },
    {
        "name": "Indeed",
        "url": "https://www.indeed.com/jobs?q=business+intern&l=Hawaii",
    },
]



def get_users():
    """Load users and support both old and new JSON formats."""
    users = helpers.load_json(helpers.USERS_FILE, [])

    if isinstance(users, dict):
        user_list = []

        for username, details in users.items():
            if isinstance(details, dict):
                user = dict(details)
                user.setdefault("username", username)
                user_list.append(user)

            elif isinstance(details, str):
                user_list.append({
                    "username": username,
                    "password": details
                })

        return user_list

    if isinstance(users, list):
        return users

    return []



def save_users(users):
    """Save registered users to users.json."""
    helpers.save_json(helpers.USERS_FILE, users)


def get_user(username):
    """Find a user by username, ignoring capitalization."""
    username = username.strip().lower()

    for user in get_users():
        if user.get("username", "").strip().lower() == username:
            return user

    return None


def get_session_ids(key):
    """Return saved internship IDs from the current browser session."""
    ids = session.get(key, [])

    if not isinstance(ids, list):
        return []

    return [str(item_id) for item_id in ids]


def login_required(view_function):
    """Only allow logged-in users to open a page or use an action."""

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if not session.get("username"):
            flash("Please log in to access that feature.")
            return redirect(url_for("login"))

        return view_function(*args, **kwargs)

    return wrapped_view


@app.context_processor
def add_template_values():
    """Make login status and saved IDs available to every template."""
    return {
        "logged_in": bool(session.get("username")),
        "username": session.get("username"),
        "cart": get_session_ids("cart"),
        "likes": get_session_ids("likes"),
    }


def saved_items(saved_ids):
    """Get the internship records saved in the cart or liked list."""
    saved_ids = [str(item_id) for item_id in saved_ids]
    internships = helpers.load_internships()

    matching_items = []

    for internship in internships:
        item_id = str(internship.get("id", ""))

        if item_id in saved_ids:
            matching_items.append(internship)

    return helpers.filter_internships(matching_items, {})


@app.route("/")
def home():
    """Show internships and apply the selected filters."""
    filters = {
        "source": request.args.get("source", ""),
        "major": request.args.get("major", ""),
        "season": request.args.get("season", ""),
        "island": request.args.get("island", ""),
        "company": request.args.get("company", ""),
        "paid": request.args.get("paid", ""),
        "hide_passed": request.args.get("hide_passed") == "on",
    }

    all_internships = helpers.load_internships()

    # Build dropdown choices from the internship data.
    options = {
        "source": sorted({
            str(item.get("source", ""))
            for item in all_internships
            if item.get("source")
        }),
        "major": sorted({
            str(item.get("major", ""))
            for item in all_internships
            if item.get("major")
        }),
        "season": sorted({
            str(item.get("season", ""))
            for item in all_internships
            if item.get("season")
        }),
        "island": sorted({
            str(item.get("island", ""))
            for item in all_internships
            if item.get("island")
        }),
        "company": sorted({
            str(item.get("company", ""))
            for item in all_internships
            if item.get("company")
        }),
    }

    internships = helpers.filter_internships(all_internships, filters)

    return render_template(
        "index.html",
        internships=internships,
        filters=filters,
        options=options,
        search_links=SEARCH_LINKS,
    )


@app.route("/cart")
@login_required
def cart_page():
    """Show internships added to the user's cart."""
    internships = saved_items(get_session_ids("cart"))
    return render_template("cart.html", internships=internships)


@app.route("/liked")
@login_required
def likes_page():
    """Show internships liked by the user."""
    internships = saved_items(get_session_ids("likes"))
    return render_template("liked.html", internships=internships)


@app.route("/cart/add/<int:internship_id>", methods=["POST"])
@login_required
def add_to_cart(internship_id):
    """Add an internship to the user's cart."""
    cart_ids = get_session_ids("cart")
    item_id = str(internship_id)

    if item_id not in cart_ids:
        cart_ids.append(item_id)

    session["cart"] = cart_ids
    flash("Internship saved to your list.")
    return redirect(request.referrer or url_for("home"))


@app.route("/cart/remove/<int:internship_id>", methods=["POST"])
@login_required
def remove_from_cart(internship_id):
    """Remove an internship from the user's cart."""
    cart_ids = get_session_ids("cart")
    item_id = str(internship_id)

    session["cart"] = [
        saved_id for saved_id in cart_ids if saved_id != item_id
    ]

    flash("Internship removed from your list.")
    return redirect(request.referrer or url_for("cart_page"))


@app.route("/like/<int:internship_id>", methods=["POST"])
@login_required
def like(internship_id):
    """Add or remove an internship from the user's liked list."""
    liked_ids = get_session_ids("likes")
    item_id = str(internship_id)

    if item_id in liked_ids:
        liked_ids.remove(item_id)
        flash("Removed from liked internships.")
    else:
        liked_ids.append(item_id)
        flash("Added to liked internships.")

    session["likes"] = liked_ids
    return redirect(request.referrer or url_for("home"))



@app.route("/register", methods=["GET", "POST"])
def register():
    """Create a user account."""
    if request.method == "POST":

        # Accept either email or username from the form.
        username = (
            request.form.get("email", "") or
            request.form.get("username", "")
        ).strip().lower()

        password = request.form.get("password", "")

        if not username or not password:
            flash("Enter both an email and password.")
            return render_template("register.html")

        if get_user(username):
            flash("That email is already registered.")
            return render_template("register.html")

        users = get_users()

        if "@" not in email or len(password) < 6:
            flash("Use a valid email and a password with at least 6 characters.")
        elif email in users:
            flash("That email already has an account. Try logging in.")
        else:
            users[email] = {
                "password_hash": generate_password_hash(password, method="pbkdf2:sha256"),
                "cart": [],
                "likes": [],
            }
            save_users(users)
            session["email"] = email
            return redirect(url_for("home"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    """Log in an existing user."""
    if request.method == "POST":

        # Accept either email or username from the form.
        username = (
            request.form.get("email", "") or
            request.form.get("username", "")
        ).strip().lower()

        password = request.form.get("password", "")

        user = get_user(username)

        password_is_correct = False

        if user:
            password_hash = user.get("password_hash", "")

            if password_hash:
                try:
                    password_is_correct = check_password_hash(
                        password_hash, password
                    )
                except (ValueError, TypeError):
                    password_is_correct = False

            elif user.get("password"):
                password_is_correct = user.get("password") == password

        if not password_is_correct:
            flash("Email or password is incorrect.")
            return render_template("login.html")

        session.clear()
        session["username"] = user["username"]
        session["cart"] = []
        session["likes"] = []

        flash("You are logged in!")
        return redirect(url_for("home"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    """Log out the current user."""
    session.pop("username", None)
    session.pop("cart", None)
    session.pop("likes", None)

    flash("You have been logged out.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
