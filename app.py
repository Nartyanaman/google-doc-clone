from flask import Flask, render_template, redirect, url_for, request, flash, jsonify, send_file
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_socketio import SocketIO, join_room, leave_room, emit
from models import db, User, Document
from config import Config
from werkzeug.security import generate_password_hash, check_password_hash
import pdfkit
import io
import os
from datetime import datetime

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init_app(app)
    return app

app = create_app()
socketio = SocketIO(app, cors_allowed_origins="*")
login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# ---------- ROUTES ----------

@app.route("/")
@login_required
def index():
    docs = Document.query.filter_by(owner_id=current_user.id).order_by(Document.updated_at.desc()).all()
    return render_template("index.html", docs=docs)

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if User.query.filter_by(username=username).first():
            flash("Username already taken")
            return redirect(url_for("register"))
        user = User(username=username, password_hash=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        flash("Registered! Please login.")
        return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for("index"))
        flash("Invalid credentials")
        return redirect(url_for("login"))
    return render_template("login.html")

@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))

@app.route("/doc/new", methods=["POST"])
@login_required
def new_doc():
    title = request.form.get("title") or "Untitled"
    doc = Document(title=title, owner_id=current_user.id, content="")
    db.session.add(doc)
    db.session.commit()
    return redirect(url_for("edit_doc", doc_id=doc.id))

@app.route("/doc/<int:doc_id>")
@login_required
def edit_doc(doc_id):
    doc = Document.query.get_or_404(doc_id)
    # only owner can edit via this route; shared tokens allow other access via /share/<token>
    if doc.owner_id != current_user.id:
        flash("You are not allowed to edit this document here.")
        return redirect(url_for("index"))
    return render_template("editor.html", doc=doc, share_url=None)

@app.route("/doc/<int:doc_id>/save", methods=["POST"])
@login_required
def save_doc(doc_id):
    doc = Document.query.get_or_404(doc_id)
    if doc.owner_id != current_user.id:
        return jsonify({"error": "forbidden"}), 403
    content = request.json.get("content", "")
    doc.content = content
    doc.updated_at = datetime.utcnow()
    db.session.commit()
    return jsonify({"status":"saved"})

@app.route("/doc/<int:doc_id>/delete", methods=["POST"])
@login_required
def delete_doc(doc_id):
    doc = Document.query.get_or_404(doc_id)
    if doc.owner_id != current_user.id:
        flash("Not allowed")
        return redirect(url_for("index"))
    db.session.delete(doc)
    db.session.commit()
    flash("Deleted")
    return redirect(url_for("index"))

@app.route("/doc/<int:doc_id>/share", methods=["POST"])
@login_required
def share_doc(doc_id):
    doc = Document.query.get_or_404(doc_id)
    if doc.owner_id != current_user.id:
        return jsonify({"error":"forbidden"}), 403
    mode = request.form.get("mode","view")
    token = doc.generate_share_token(mode)
    db.session.commit()
    share_url = url_for("open_shared", token=token, _external=True)
    return jsonify({"share_url": share_url})

@app.route("/share/<token>")
def open_shared(token):
    doc = Document.query.filter_by(share_token=token).first_or_404()
    # If view-only but someone tries to edit, we will disable editing in frontend based on share_mode.
    return render_template("editor.html", doc=doc, share_url=None, shared=True)

@app.route("/doc/<int:doc_id>/download")
@login_required
def download_pdf(doc_id):
    doc = Document.query.get_or_404(doc_id)
    if doc.owner_id != current_user.id:
        flash("Not allowed")
        return redirect(url_for("index"))
    # render HTML fragment and convert to PDF
    rendered = render_template("editor_print.html", doc=doc)
    # pdfkit config
    config = None
    wkpath = app.config.get("WKHTMLTOPDF_PATH")
    if wkpath:
        config = pdfkit.configuration(wkhtmltopdf=wkpath)
    pdf = pdfkit.from_string(rendered, False, configuration=config)
    return send_file(io.BytesIO(pdf), mimetype="application/pdf", as_attachment=True, download_name=f"{doc.title}.pdf")

# ---------- SOCKET.IO ----------

@socketio.on("join")
def handle_join(data):
    room = f"doc-{data['doc_id']}"
    join_room(room)
    # optionally send current doc content to the joining client
    doc = Document.query.get(int(data["doc_id"]))
    if doc:
        emit("load-document", {"content": doc.content}, room=request.sid)

@socketio.on("leave")
def handle_leave(data):
    room = f"doc-{data['doc_id']}"
    leave_room(room)

@socketio.on("delta")  # receive Quill delta and broadcast to others
def handle_delta(data):
    doc_id = int(data["doc_id"])
    delta = data["delta"]
    room = f"doc-{doc_id}"
    # broadcast delta to all in room except sender
    emit("remote-delta", {"delta": delta}, room=room, include_self=False)
    # optionally update server copy (naive approach: apply delta client-side and save periodically)
    # We'll not apply deltas server-side here to avoid complexity — rely on autosave from clients.

if __name__ == "__main__":
    # use socketio.run for proper SocketIO server
    socketio.run(app, debug=True)
