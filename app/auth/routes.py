from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app.extensions import db
from app.models.user import User
from app.auth.forms import (
    LoginForm, ForgotPasswordForm, ResetPasswordForm, ChangePasswordForm,
)
from app.utils.tokens import generate_reset_token, is_token_valid
from app.utils.email import send_password_reset_email
from app.utils.roles import Role

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


DASHBOARD_ROUTES = {
    Role.SUPER_ADMIN: "dashboard.super_admin",
    Role.ADMIN: "dashboard.admin",
    Role.FINANCIAL_OFFICER: "dashboard.financial_officer",
    Role.RECORDS_OFFICER: "dashboard.records_officer",
    Role.COMPLIANCE_OFFICER: "dashboard.compliance_officer",
    Role.DATA_OFFICER: "dashboard.data_officer",
    Role.COMMUNICATIONS_OFFICER: "dashboard.communications_officer",
    Role.PROGRAMS_OFFICER: "dashboard.programs_officer",
    Role.MINISTRY_LEADER: "dashboard.ministry_leader",
    Role.HEALTH_OFFICER: "dashboard.health_officer",
}


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for(DASHBOARD_ROUTES.get(current_user.role, "main.index")))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()
        if user and user.is_active and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            user.last_login = datetime.utcnow()
            db.session.commit()

            if user.must_change_password:
                flash("You must set a new password before continuing.", "warning")
                return redirect(url_for("auth.change_password"))

            flash(f"Welcome back, {user.first_name}.", "success")
            return redirect(url_for(DASHBOARD_ROUTES.get(user.role, "main.index")))
        flash("Invalid email or password.", "danger")

    return render_template("auth/login.html", form=form)


@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been signed out.", "info")
    return redirect(url_for("auth.login"))


@auth_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if current_user.is_authenticated:
        return redirect(url_for("auth.change_password"))

    form = ForgotPasswordForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data.lower().strip()).first()

        # Always show the same message to prevent email enumeration
        flash(
            "If an account exists with that email, we've sent a reset link. "
            "Check your inbox (and spam folder).",
            "info",
        )

        if user and user.is_active:
            token, expires = generate_reset_token()
            user.reset_token = token
            user.reset_token_expires = expires
            db.session.commit()
            send_password_reset_email(user, token)

        return redirect(url_for("auth.login"))

    return render_template("auth/forgot_password.html", form=form)


@auth_bp.route("/reset-password/<token>", methods=["GET", "POST"])
def reset_password(token):
    user = User.query.filter_by(reset_token=token).first()

    if not user or not is_token_valid(user, token):
        flash("This reset link is invalid or has expired. Please request a new one.", "danger")
        return redirect(url_for("auth.forgot_password"))

    form = ResetPasswordForm()
    if form.validate_on_submit():
        user.set_password(form.password.data)
        user.reset_token = None
        user.reset_token_expires = None
        user.must_change_password = False
        db.session.commit()

        flash("Password updated. You can now sign in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("auth/reset_password.html", form=form, token=token)


@auth_bp.route("/change-password", methods=["GET", "POST"])
@login_required
def change_password():
    form = ChangePasswordForm()

    if form.validate_on_submit():
        if not current_user.check_password(form.current_password.data):
            flash("Your current password is incorrect.", "danger")
            return render_template("auth/change_password.html", form=form)

        current_user.set_password(form.new_password.data)
        current_user.must_change_password = False
        db.session.commit()
        flash("Password changed successfully.", "success")
        return redirect(url_for(DASHBOARD_ROUTES.get(current_user.role, "main.index")))

    return render_template("auth/change_password.html", form=form)