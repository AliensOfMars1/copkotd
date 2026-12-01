from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.extensions import db
from app.auth.decorators import role_required
from app.utils.roles import Role
from app.models.ministry_report import MinistryReport
from app.ministries.forms import MinistryReportForm

ministry_reports_bp = Blueprint("ministry_reports", __name__, url_prefix="/ministry-reports")


@ministry_reports_bp.route("/", methods=["GET"])
@login_required
@role_required(Role.MINISTRY_LEADER, Role.SUPER_ADMIN, Role.ADMIN)
def list_reports():
    """View reports. Ministry leaders see only their own; Admins see all."""
    if current_user.role == Role.MINISTRY_LEADER:
        reports = MinistryReport.query.filter_by(
            ministry_id=current_user.ministry_id
        ).order_by(MinistryReport.reporting_month.desc()).all()
    else:
        reports = MinistryReport.query.order_by(MinistryReport.reporting_month.desc()).all()
        
    return render_template("ministry_reports/list.html", reports=reports)


@ministry_reports_bp.route("/new", methods=["GET", "POST"])
@login_required
@role_required(Role.MINISTRY_LEADER)
def submit_report():
    """Ministry Leader submits a new monthly report."""
    if not current_user.ministry_id:
        flash("You must be assigned to a ministry to submit a report.", "warning")
        return redirect(url_for("dashboard.ministry_leader"))

    form = MinistryReportForm()
    
    if form.validate_on_submit():
        # Calculate balance automatically
        balance = (form.total_offering.data + (form.other_income.data or 0)) - form.total_expenditure.data
        
        report = MinistryReport(
            ministry_id=current_user.ministry_id,
            reporting_month=form.reporting_month.data,
            meetings_held=form.meetings_held.data,
            total_attendance=form.total_attendance.data,
            average_attendance=form.average_attendance.data,
            souls_won=form.souls_won.data,
            souls_retained=form.souls_retained.data,
            water_baptized=form.water_baptized.data,
            mentors_assigned=form.mentors_assigned.data,
            new_converts_class=form.new_converts_class.data,
            integrated_into_ministry=form.integrated_into_ministry.data,
            activities_description=form.activities_description.data,
            total_offering=form.total_offering.data,
            other_income=form.other_income.data or 0.0,
            total_expenditure=form.total_expenditure.data,
            balance=balance,
            challenges=form.challenges.data,
            planned_activities=form.planned_activities.data,
            target_souls=form.target_souls.data,
            projected_attendance_growth=form.projected_attendance_growth.data,
            status="submitted",
            submitted_by=current_user.id,
            submitted_at=datetime.utcnow()
        )
        
        db.session.add(report)
        db.session.commit()
        flash("Monthly report submitted successfully.", "success")
        return redirect(url_for("ministry_reports.list_reports"))

    # Pre-fill the current month automatically (e.g., "2026-12")
    if request.method == "GET":
        form.reporting_month.data = datetime.utcnow().strftime("%Y-%m")

    return render_template("ministry_reports/form.html", form=form)