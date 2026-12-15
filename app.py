"""Flask application for the Hawaiʻi Internship Tracker."""

import os
import re
from functools import wraps
from urllib.parse import quote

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


def get_users():
    """Load users as an email-keyed mapping from current or legacy JSON formats."""
    data = helpers.load_json(helpers.USERS_FILE, {})
    if isinstance(data, dict):
        entries = data.items()
    elif isinstance(data, list):
        entries = (
            (user.get("username") or user.get("email", ""), user)
            for user in data
            if isinstance(user, dict)
        )
    else:
        return {}

    users = {}
    for identifier, details in entries:
        email = str(identifier).strip().lower()
        if not email:
            continue

        if isinstance(details, dict):
            user = dict(details)
        elif isinstance(details, str):
            user = {"password": details}
        else:
            continue

        user.setdefault("username", email)
        user.setdefault("cart", [])
        user.setdefault("likes", [])
        users[email] = user

    return users


def save_users(users):
    """Save users to users.json using the current email-keyed format."""
    helpers.save_json(helpers.USERS_FILE, users)


def get_user(username):
    """Find a user by email, ignoring capitalization and surrounding whitespace."""
    email = str(username or "").strip().lower()
    return get_users().get(email)


def current_user_email():
    """Return the signed-in user's email from the current session."""
    return str(session.get("email") or session.get("username") or "").strip().lower()


def save_user_list(key, item_ids):
    """Persist the current user's cart or likes to users.json."""
    email = current_user_email()
    users = get_users()
    user = users.get(email)
    if user is None:
        return

    user[key] = [
        int(item_id) if str(item_id).isdigit() else str(item_id)
        for item_id in item_ids
    ]
    save_users(users)


def get_session_ids(key):
    """Return saved internship IDs from the session or signed-in user's record."""
    if key in session:
        ids = session[key]
    else:
        user = get_user(current_user_email())
        ids = user.get(key, []) if user else []

    if not isinstance(ids, list):
        return []

    return [str(item_id) for item_id in ids]


def login_required(view_function):
    """Only allow logged-in users to open a page or use an action."""

    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if not current_user_email():
            flash("Please log in to access that feature.")
            return redirect(url_for("login"))

        return view_function(*args, **kwargs)

    return wrapped_view


@app.context_processor
def add_template_values():
    """Make login status and saved IDs available to every template."""
    return {
        "logged_in": bool(current_user_email()),
        "username": current_user_email(),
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


def internship_list_body(internships):
    """Build plain-text details for opening a prefilled email draft."""
    return "\n\n".join(
        f"{item['title']} — {item['company']}\n{item['url']}"
        for item in internships
    )


def gmail_compose_url(email, internships):
    """Create a Gmail compose URL without sending email on the user's behalf."""
    subject = quote("My internship list", safe="")
    recipient = quote(email, safe="@")
    body = quote(internship_list_body(internships), safe="")
    return (
        "https://mail.google.com/mail/?view=cm&fs=1"
        f"&to={recipient}&su={subject}&body={body}"
    )


def default_email_url(email, internships):
    """Create a mailto link for users who prefer their system email app."""
    subject = quote("My internship list", safe="")
    recipient = quote(email, safe="@")
    body = quote(internship_list_body(internships), safe="")
    return f"mailto:{recipient}?subject={subject}&body={body}"


@app.route("/")
def home():
    """Show internships and apply the selected filters."""
    filters = {
        "source": request.args.get("source", ""),
        "major": request.args.get("major", ""),
        "season": request.args.get("season", ""),
        "location": request.args.get("location", ""),
        "region": request.args.get("region", "hawaii_remote"),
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
            and str(item.get("major")).strip().casefold() != "unknown"
        }),
        "season": sorted({
            str(item.get("season", ""))
            for item in all_internships
            if item.get("season")
            and str(item.get("season")).strip().casefold() != "unknown"
        }),
        "location": sorted({
            str(item.get("location") or item.get("island", ""))
            for item in all_internships
            if item.get("location") or item.get("island")
            if str(item.get("location") or item.get("island", "")).strip().casefold() != "unknown"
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
    )


@app.route("/cart")
@login_required
def cart_page():
    """Show internships added to the user's cart."""
    internships = saved_items(get_session_ids("cart"))
    return render_template(
        "cart.html",
        internships=internships,
        email_default_url=default_email_url(current_user_email(), internships),
    )


@app.route("/cart/email")
@login_required
def email_cart():
    """Open a prefilled Gmail draft containing the current cart."""
    internships = saved_items(get_session_ids("cart"))
    if not internships:
        flash("Your cart is empty.")
        return redirect(url_for("cart_page"))

    return redirect(gmail_compose_url(current_user_email(), internships))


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
    save_user_list("cart", cart_ids)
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
    save_user_list("cart", session["cart"])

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
    save_user_list("likes", liked_ids)
    return redirect(request.referrer or url_for("home"))



@app.route("/register", methods=["GET", "POST"])
def register():
    """Create a user account."""
    if request.method == "POST":
        email = (
            request.form.get("email", "") or request.form.get("username", "")
        ).strip().lower()
        password = request.form.get("password", "")

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            flash("Enter a valid email address.")
            return render_template("register.html")

        if not password or len(password) < 6:
            flash("Use a password with at least 6 characters.")
            return render_template("register.html")

        users = get_users()
        if email in users:
            flash("That email is already registered.")
            return render_template("register.html")

        users[email] = {
            "username": email,
            "password_hash": generate_password_hash(
                password,
                method="pbkdf2:sha256",
            ),
            "cart": [],
            "likes": [],
        }
        save_users(users)
        session.clear()
        session["email"] = email
        session["username"] = email
        session["cart"] = []
        session["likes"] = []
        flash("Your account has been created.")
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

        user_email = str(user.get("username") or username).strip().lower()
        session.clear()
        session["username"] = user_email
        session["email"] = user_email
        session["cart"] = (
            user.get("cart", []) if isinstance(user.get("cart"), list) else []
        )
        session["likes"] = (
            user.get("likes", []) if isinstance(user.get("likes"), list) else []
        )

        flash("You are logged in!")
        return redirect(url_for("home"))

    return render_template("login.html")

@app.route("/logout")
def logout():
    """Log out the current user."""
    session.clear()
    flash("You have been logged out.")
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
