# app.py: the main Flask app for the Hawaii Intern Tracker
# December 4, 2026
# Yelena, Kaumu, and Kadie

import os
from urllib.parse import quote

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

import helpers

# load the .env file if python-dotenv is installed (it's optional)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-only-change-me")

# links to each job site's search page
SEARCH_LINKS = [
    {"name": "Handshake", "url": "https://app.joinhandshake.com/home"},
    {"name": "LinkedIn", "url": "https://www.linkedin.com/jobs/search/?keywords=business%20intern&location=Hawaii"},
    {"name": "Indeed", "url": "https://www.indeed.com/jobs?q=business+intern&l=Hawaii"},
]


# helpers

def get_users():
    return helpers.load_json(helpers.USERS_FILE, {})


def save_users(users):
    helpers.save_json(helpers.USERS_FILE, users)


def get_user():
    # returns the logged-in user's info, or None if nobody is logged in
    return get_users().get(session.get("email"))


@app.context_processor
def add_user_to_templates():
    # these variables are available in every template
    user = get_user()
    if user is None:
        return {"logged_in": False, "cart": [], "likes": []}
    return {
        "logged_in": True,
        "cart": user.get("cart", []),
        "likes": user.get("likes", []),
    }


def saved_items(ids):
    # get the internships with these ids, soonest deadline first
    items = []
    for internship in helpers.load_internships():
        if internship["id"] in ids:
            items.append(helpers.add_status(internship))
    items.sort(key=lambda i: (i.get("days_left", 0) < 0, i.get("deadline", "")))
    return items


def make_email_text(items):
    # builds the email body from the list of internships
    lines = []
    for i in items:
        # use the pretty deadline if it exists, otherwise the plain one
        deadline = i.get("deadline_pretty") or i.get("deadline", "")
        lines.append(f'{i["title"]} at {i["company"]} (apply by {deadline}): {i["url"]}')
    # \r\n is the line break that email apps expect
    return "My Hawaii internship shortlist:\r\n\r\n" + "\r\n".join(lines)


def make_gmail_link(items, to_email):
    # a link that opens a Gmail compose window with everything filled in
    subject = quote("My internship shortlist", safe="")
    body = quote(make_email_text(items), safe="")
    to = quote(to_email, safe="@")
    return f"https://mail.google.com/mail/?view=cm&fs=1&to={to}&su={subject}&body={body}"


def make_mailto_link(items, to_email):
    # a link that opens the computer's default email app
    subject = quote("My internship shortlist", safe="")
    body = quote(make_email_text(items), safe="")
    to = quote(to_email, safe="@")
    return f"mailto:{to}?subject={subject}&body={body}"


# homepage

@app.route("/")
def home():
    internships = helpers.load_internships()

    # filters come from the URL, like /?major=MIS&season=Summer
    filters = {}
    for name in ["source", "major", "season", "island", "company", "paid"]:
        filters[name] = request.args.get(name, "")
    filters["hide_passed"] = request.args.get("hide_passed") == "on"

    # dropdown choices are whatever values exist in the data
    options = {}
    for field in ["source", "major", "season", "island", "company"]:
        options[field] = sorted({i[field] for i in internships})

    results = helpers.filter_internships(internships, filters)
    return render_template("index.html", internships=results, filters=filters,
                           options=options, search_links=SEARCH_LINKS)


# add to cart and likes

@app.route("/cart")
def cart_page():
    user = get_user()
    if user is None:
        return redirect(url_for("login"))

    items = saved_items(user.get("cart", []))
    mailto = make_mailto_link(items, session["email"])
    gmail = make_gmail_link(items, session["email"])

    return render_template("saved.html", title="Your cart", items=items,
                           mailto=mailto, gmail=gmail,
                           empty_text="Your cart is empty. Add internships you plan to apply for.")


@app.route("/cart/email")
def email_cart():
    # sends the user straight to a Gmail compose window
    user = get_user()
    if user is None:
        return redirect(url_for("login"))

    items = saved_items(user.get("cart", []))
    if len(items) == 0:
        flash("Your cart is empty.")
        return redirect(url_for("cart_page"))

    return redirect(make_gmail_link(items, session["email"]))


@app.route("/liked")
def likes_page():
    user = get_user()
    if user is None:
        return redirect(url_for("login"))

    return render_template("saved.html", title="Liked internships",
                           items=saved_items(user.get("likes", [])),
                           mailto=None, gmail=None,
                           empty_text="Nothing liked yet. Tap Like on any internship.")


@app.route("/cart/add/<int:internship_id>", methods=["POST"])
def add_to_cart(internship_id):
    users = get_users()
    email = session.get("email")
    if email not in users:
        return redirect(url_for("login"))

    cart = users[email].setdefault("cart", [])
    if internship_id not in cart:
        cart.append(internship_id)
    save_users(users)
    return redirect(request.referrer or url_for("home"))


@app.route("/cart/remove/<int:internship_id>", methods=["POST"])
def remove_from_cart(internship_id):
    users = get_users()
    email = session.get("email")
    if email not in users:
        return redirect(url_for("login"))

    cart = users[email].setdefault("cart", [])
    if internship_id in cart:
        cart.remove(internship_id)
    save_users(users)
    return redirect(request.referrer or url_for("home"))


@app.route("/like/<int:internship_id>", methods=["POST"])
def like(internship_id):
    users = get_users()
    email = session.get("email")
    if email not in users:
        return redirect(url_for("login"))

    liked = users[email].setdefault("likes", [])
    if internship_id in liked:
        liked.remove(internship_id)   # clicking again un-likes it
    else:
        liked.append(internship_id)
    save_users(users)
    return redirect(request.referrer or url_for("home"))


# accounts

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        users = get_users()

        if "@" not in email or len(password) < 6:
            flash("Use a valid email and a password with at least 6 characters.")
        elif email in users:
            flash("That email already has an account. Try logging in.")
        else:
            users[email] = {
                "password_hash": generate_password_hash(password),
                "cart": [],
                "likes": [],
            }
            save_users(users)
            session["email"] = email
            return redirect(url_for("home"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        user = get_users().get(email)

        if user and check_password_hash(user["password_hash"], password):
            session["email"] = email
            return redirect(url_for("home"))
        flash("Email or password is incorrect.")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)