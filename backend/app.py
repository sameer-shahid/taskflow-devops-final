from datetime import datetime
import os

from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True)
    completed = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description or "",
            "completed": bool(self.completed),
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


def _database_uri():
    uri = os.environ.get(
        "DATABASE_URL",
        "postgresql://taskuser:taskpass@db:5432/taskdb",
    )
    if uri.startswith("postgres://"):
        uri = uri.replace("postgres://", "postgresql://", 1)
    return uri


def create_app(test_config=None):
    app = Flask(__name__)
    app.config["SQLALCHEMY_DATABASE_URI"] = _database_uri()
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    with app.app_context():
        db.create_all()

    @app.get("/health")
    def health():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify({"status": "healthy", "db": "connected", "service": "backend"}), 200
        except Exception as exc:
            return jsonify({"status": "unhealthy", "error": str(exc)}), 500

    @app.get("/api/tasks")
    def list_tasks():
        tasks = Task.query.order_by(Task.created_at.desc()).all()
        return jsonify([task.to_dict() for task in tasks])

    @app.post("/api/tasks")
    def create_task():
        payload = request.get_json(silent=True) or {}
        title = str(payload.get("title", "")).strip()
        description = str(payload.get("description", "")).strip()
        if not title:
            return jsonify({"error": "title is required"}), 400

        task = Task(title=title, description=description)
        db.session.add(task)
        db.session.commit()
        return jsonify(task.to_dict()), 201

    @app.patch("/api/tasks/<int:task_id>/toggle")
    def toggle_task(task_id):
        task = Task.query.get_or_404(task_id)
        task.completed = not task.completed
        db.session.commit()
        return jsonify(task.to_dict())

    @app.delete("/api/tasks/<int:task_id>")
    def delete_task(task_id):
        task = Task.query.get_or_404(task_id)
        db.session.delete(task)
        db.session.commit()
        return jsonify({"deleted": task_id})

    @app.get("/api/stats")
    def stats():
        tasks = Task.query.all()
        total = len(tasks)
        done = sum(1 for task in tasks if task.completed)
        return jsonify({"total": total, "done": done, "pending": total - done})

    return app


app = create_app() if os.environ.get("TASKFLOW_SKIP_APP_INIT") != "1" else None


if __name__ == "__main__":
    create_app().run(host="0.0.0.0", port=5000, debug=False)
