from datetime import datetime
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///todo.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret")

db = SQLAlchemy(app)


class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    tag = db.Column(db.String(50), nullable=True)
    priority = db.Column(db.Integer, default=2)  # 1=High,2=Med,3=Low
    due_date = db.Column(db.Date, nullable=True)
    done = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


# Create tables at startup (Flask 3+ compatible)
with app.app_context():
    db.create_all()

    def __repr__(self):
        return f"<Task {self.id} {self.title[:20]}>"


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        tag = request.form.get("tag", "").strip() or None
        priority = int(request.form.get("priority", 2))
        due_raw = request.form.get("due_date", "").strip()
        due_date = None
        if due_raw:
            try:
                due_date = datetime.strptime(due_raw, "%Y-%m-%d").date()
            except ValueError:
                flash("Invalid date format. Use YYYY-MM-DD.")
        if not title:
            flash("Title is required.")
        else:
            t = Task(title=title, tag=tag,
                     priority=priority, due_date=due_date)
            db.session.add(t)
            db.session.commit()
            flash("Task added!")
        return redirect(url_for("index"))

    sort = request.args.get("sort", "created_at")
    order = Task.created_at.desc() if sort == "created_at" else Task.due_date.asc()
    tasks = Task.query.order_by(order, Task.priority.asc()).all()
    remaining = Task.query.filter_by(done=False).count()
    return render_template("index.html", tasks=tasks, remaining=remaining)


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle(task_id):
    task = Task.query.get_or_404(task_id)
    task.done = not task.done
    db.session.commit()
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    flash("Task deleted.")
    return redirect(url_for("index"))


@app.route("/clear_completed", methods=["POST"])
def clear_completed():
    Task.query.filter_by(done=True).delete()
    db.session.commit()
    flash("Completed tasks cleared.")
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
