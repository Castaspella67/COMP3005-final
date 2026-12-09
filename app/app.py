import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash

# import member
# # import

#Connection
def get_connection():
    return psycopg2.connect(
        host="localhost",
        port=5432,
        database="fitness_club",
        user="postgres",
        password="password",
        cursor_factory=RealDictCursor
    )


app = Flask(__name__)
app.secret_key = "ladnjasdjasbkdasbdhjkasbhjdasbd"


# Database operations

def create_user(email, password, role):
    password_hash = generate_password_hash(password)

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO users (email, password_hash, role)
                VALUES (%s, %s, %s)
            """, (email, password_hash, role))

        conn.commit()

    except psycopg2.errors.UniqueViolation:
        conn.rollback()
        flash('An account with that email already exists')
        return False

    except Exception:
        conn.rollback()
        flash('idk smth went wrong')
        raise

    finally:
        conn.close()
    return True


def authenticate_user(email, password):
    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT user_id, email, password_hash, role
                FROM users
                WHERE email = %s
            """, (email,))

            print(cur)
            user = cur.fetchone()

        if user is None:
            flash('Account Doesnt Exist')
            return None

        print(user)
        if not check_password_hash(user["password_hash"], password):
            flash('Account Exists but wrong passowrd')
            return None
        return user
    finally:
        conn.close()

# Home page




















def role_check(role):
    if "user_id" not in session:
        return redirect("/login")

    if session.get("role") != role:
        return "Forbidden", 403

@app.route("/member/health", methods=["GET", "POST"])
def member_health():

    role_check("member")
    user_id = session["user_id"]
    conn = get_connection()

    try:
        with conn.cursor() as cur:

            if request.method == "POST":

                metric_type = request.form["metric_type"]
                metric_value = request.form["metric_value"]
                unit = request.form["unit"]
                recorded_date = request.form["recorded_date"]

                cur.execute("""
                    INSERT INTO healthmetric
                    (user_id, metric_type, metric_value, unit, recorded_date)
                    VALUES (%s, %s, %s, %s, %s)
                """, (
                    user_id,
                    metric_type,
                    metric_value,
                    unit,
                    recorded_date
                ))

                conn.commit()

                flash("Health measurement recorded.")
                return redirect("/member/health")

            #Return regardless, since we want to show updated version
            cur.execute("""
                SELECT metric_id, metric_type, metric_value,
                       unit, recorded_date
                FROM healthmetric
                WHERE user_id = %s
                ORDER BY recorded_date DESC, metric_id DESC
            """, (user_id,))

            metrics = cur.fetchall()

        return render_template(
            "member_health.html",
            metrics=metrics
        )

    finally:
        conn.close()

@app.route("/member/goals", methods=["GET", "POST"])
def member_goals():
    role_check("member")
    if "user_id" not in session:
        return redirect("/login")

    if session.get("role") != "member":
        return "Forbidden", 403

    user_id = session["user_id"]
    conn = get_connection()

    try:
        with conn.cursor() as cur:

            if request.method == "POST":

                description = request.form["goal_description"]
                target_date = request.form["target_date"] or None
                status = request.form["goal_status"]

                cur.execute("""
                    INSERT INTO fitnessgoal
                        (user_id, goal_description, target_date, goal_status)
                    VALUES (%s, %s, %s, %s)
                """, (user_id, description, target_date, status))

                conn.commit()
                flash("Fitness goal added successfully.")

                return redirect("/member/goals")

            cur.execute("""
                SELECT *
                FROM fitnessgoal
                WHERE user_id = %s
                ORDER BY target_date
            """, (user_id,))

            goals = cur.fetchall()

        return render_template("member_goals.html", goals=goals)

    finally:
        conn.close()













@app.route("/")
def index():

    if "user_id" not in session:
        return redirect("/login")

    role = session["role"]

    if role == "admin":
        return redirect("/admin")

    elif role == "trainer":
        return redirect("/trainer")

    else:
        return redirect("/member")


# Course Registration

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]
        role = request.form["role"]

        #Check if email exists already 
        #nvm I can handle error when inserting

        # Only allow public member/trainer registration
        if role not in ("member", "trainer"):
            return "Invalid role", 400

        # if len(password) < 8:
        #     return "Password must be at least 8 characters", 400

        try:

            #Send em back if an error occurs
            if create_user(email, password, role):
               return redirect("/login")
            else:
                return redirect("/register")

        except Exception as e:
            print("Registration error:", e)
            return "Registration failed.. not sure why", 400

    return render_template("create_account.html")


# Login

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        user = authenticate_user(email, password)

        if user is None:
            # flash('Account Doesnt Exist')
            return redirect("/login")
            # return "Invalid email or password", 401

        # Start session
        session.clear()
        session["user_id"] = user["user_id"]
        session["role"] = user["role"]

        return redirect("/")

    return render_template("login.html")


# -------------------------
# Member page
# -------------------------

@app.route("/member")
def member():

    if session.get("role") != "member":
        return "Forbidden", 403

    

    return render_template("member.html")


# -------------------------
# Trainer page
# -------------------------

@app.route("/trainer")
def trainer():

    if session.get("role") != "trainer":
        return "Forbidden", 403

    return render_template("trainer.html")


# -------------------------
# Admin page
# -------------------------

@app.route("/admin")
def admin():

    if session.get("role") != "admin":
        return "Forbidden", 403

    return render_template("admin.html")


# -------------------------
# Logout
# -------------------------

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)
