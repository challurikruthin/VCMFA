from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file, jsonify
import os
import base64
from io import BytesIO
from database import (init_db, create_user, get_user, check_password,
                      increment_failed_attempts, reset_failed_attempts,
                      update_last_login, add_login_history, get_login_history)
from vc_algorithm import (generate_secret_image, generate_shares, save_share,
                           compute_hash, verify_share, array_to_image, image_to_binary)
from PIL import Image
import numpy as np

app = Flask(__name__)
app.secret_key = "vcmfa_secret_2024_fixed"
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
app.config['SESSION_COOKIE_SECURE'] = False

BASE    = os.path.dirname(os.path.abspath(__file__))
SHARES  = os.path.join(BASE, "shares")
UPLOADS = os.path.join(BASE, "uploads")
os.makedirs(SHARES,  exist_ok=True)
os.makedirs(UPLOADS, exist_ok=True)

def img_to_base64(img):
    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode("utf-8")

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    if not username or not password:
        flash("Both fields are required.", "error")
        return render_template("register.html")
    if len(username) < 3:
        flash("Username must be at least 3 characters.", "error")
        return render_template("register.html")
    if len(password) < 6:
        flash("Password must be at least 6 characters.", "error")
        return render_template("register.html")
    if get_user(username):
        flash("Username already taken.", "error")
        return render_template("register.html")
    secret_path = os.path.join(SHARES, f"{username}_secret.png")
    share1_path = os.path.join(SHARES, f"{username}_share1.png")
    share2_path = os.path.join(SHARES, f"{username}_share2.png")
    secret_img     = generate_secret_image(username, save_path=secret_path)
    share1, share2 = generate_shares(secret_img)
    save_share(share1, share1_path)
    save_share(share2, share2_path)
    share2_hash    = compute_hash(share2)
    if not create_user(username, password, share1_path, share2_hash):
        flash("Registration failed. Try again.", "error")
        return render_template("register.html")
    session.clear()
    session["reg_user"]       = username
    session["reg_share_path"] = share2_path
    return redirect(url_for("download_share"))

@app.route("/download_share")
def download_share():
    username = session.get("reg_user")
    if not username:
        return redirect(url_for("register"))
    return render_template("download_share.html", username=username)

@app.route("/get_share")
def get_share():
    path = session.get("reg_share_path")
    if path and os.path.exists(path):
        return send_file(path, as_attachment=True,
                         download_name="my_vc_share_key.png",
                         mimetype="image/png")
    flash("Share file not found.", "error")
    return redirect(url_for("register"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        session.pop("pending_user",    None)
        session.pop("pending_s2_hash", None)
        session.pop("pending_s1_path", None)
        return render_template("login.html")
    username = request.form.get("username", "").strip()
    password = request.form.get("password", "").strip()
    if not username or not password:
        flash("Both fields are required.", "error")
        return render_template("login.html")
    user = get_user(username)
    if not user:
        flash("Invalid username or password.", "error")
        return render_template("login.html")
    if user["locked"]:
        flash("Account locked after 3 failed attempts!", "error")
        return render_template("login.html")
    if not check_password(username, password):
        flash("Invalid username or password.", "error")
        return render_template("login.html")
    session["pending_user"]    = username
    session["pending_s2_hash"] = user["share2_hash"]
    session["pending_s1_path"] = user["share1_path"]
    flash("Password verified! Now upload your share key.", "success")
    return redirect(url_for("verify"))

@app.route("/verify", methods=["GET", "POST"])
def verify():
    if "pending_user" not in session:
        session.pop("pending_user",    None)
        session.pop("pending_s2_hash", None)
        session.pop("pending_s1_path", None)
        return redirect(url_for("login"))
    username = session["pending_user"]
    if request.method == "GET":
        return render_template("verify.html", username=username)
    file = request.files.get("share_file")
    if not file or file.filename == "":
        flash("Please select your share key image.", "error")
        return render_template("verify.html", username=username)
    tmp = os.path.join(UPLOADS, f"tmp_{username}.png")
    file.save(tmp)
    ok = verify_share(tmp, session["pending_s2_hash"])
    if ok:
        share1_arr = image_to_binary(Image.open(session["pending_s1_path"]))
        share2_arr = image_to_binary(Image.open(tmp))
        reconstructed = np.bitwise_xor(share1_arr, share2_arr)
        recon_img  = array_to_image(reconstructed)
        share1_img = Image.open(session["pending_s1_path"])
        share2_img = Image.open(tmp)
        # Save to files instead of session
        recon_path  = os.path.join(UPLOADS, f"{username}_recon.png")
        s1disp_path = os.path.join(UPLOADS, f"{username}_s1disp.png")
        s2disp_path = os.path.join(UPLOADS, f"{username}_s2disp.png")
        recon_img.save(recon_path)
        share1_img.save(s1disp_path)
        share2_img.save(s2disp_path)
        session["recon_path"]  = recon_path
        session["s1disp_path"] = s1disp_path
        session["s2disp_path"] = s2disp_path
        if os.path.exists(tmp):
            os.remove(tmp)
        reset_failed_attempts(username)
        update_last_login(username)
        add_login_history(username, "SUCCESS", "Both factors verified")
        session["user"] = username
        session.pop("pending_user",    None)
        session.pop("pending_s2_hash", None)
        session.pop("pending_s1_path", None)
        return redirect(url_for("dashboard"))
    else:
        if os.path.exists(tmp):
            os.remove(tmp)
        increment_failed_attempts(username)
        user = get_user(username)
        remaining = max(0, 3 - user["failed_attempts"])
        add_login_history(username, "FAILED", "Wrong share key")
        if user["locked"]:
            flash("Account locked! Too many failed attempts.", "error")
        else:
            flash(f"Wrong share key! {remaining} attempt(s) remaining.", "error")
        return render_template("verify.html", username=username)

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    username   = session["user"]
    history    = get_login_history(username)
    user       = get_user(username)
    recon_b64  = None
    share1_b64 = None
    share2_b64 = None
    if session.get("recon_path") and os.path.exists(session["recon_path"]):
        recon_b64  = img_to_base64(Image.open(session["recon_path"]))
        share1_b64 = img_to_base64(Image.open(session["s1disp_path"]))
        share2_b64 = img_to_base64(Image.open(session["s2disp_path"]))
    return render_template("dashboard.html",
                           username=username,
                           history=history,
                           last_login=user["last_login"],
                           recon_b64=recon_b64,
                           share1_b64=share1_b64,
                           share2_b64=share2_b64)
@app.route("/demo")
def demo():
    return render_template("demo.html")

@app.route("/attack")
def attack():
    return render_template("attack.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("home"))

if __name__ == "__main__":
    init_db()
    print("\n" + "="*50)
    print("  VC-MFA System Running!")
    print("  Open: http://127.0.0.1:5000")
    print("="*50 + "\n")
    app.run(debug=True)