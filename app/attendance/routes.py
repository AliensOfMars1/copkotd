from datetime import datetime
from flask import Blueprint, render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.extensions import db
from app.auth.decorators import role_required
from app.utils.roles import Role
from app.models.member import Member
from app.models.attendance import AttendanceEvent, AttendanceRecord
from app.attendance.forms import AttendanceEventForm

attendance_bp = Blueprint("attendance", __name__, url_prefix="/attendance")

ALLOWED_ROLES = (Role.SUPER_ADMIN, Role.DATA_OFFICER, Role.RECORDS_OFFICER)

@attendance_bp.route("/", methods=["GET"])
@login_required
@role_required(*ALLOWED_ROLES)
def list_events():
    """List all past attendance events."""
    events = AttendanceEvent.query.order_by(AttendanceEvent.date.desc()).all()
    return render_template("attendance/list.html", events=events)


@attendance_bp.route("/new", methods=["GET", "POST"])
@login_required
@role_required(*ALLOWED_ROLES)
def take_attendance():
    """Create a new event and take attendance."""
    form = AttendanceEventForm()
    
    if form.validate_on_submit():
        # Create the event
        event = AttendanceEvent(
            date=form.date.data,
            meeting_type=form.meeting_type.data,
            created_by=current_user.id
        )
        db.session.add(event)
        db.session.flush() # Get the event ID before committing

        # Process the checked members from the hidden input
        present_member_ids = request.form.getlist("present_members[]")
        
        total_males = 0
        total_females = 0
        total_children = 0

        for m_id in present_member_ids:
            member = Member.query.get(m_id)
            if member:
                # Create the record
                record = AttendanceRecord(
                    event_id=event.id,
                    member_id=member.id,
                    status="present",
                    check_in_time=datetime.utcnow()
                )
                db.session.add(record)
                
                # Calculate totals for the event summary
                if member.age_group == 'child':
                    total_children += 1
                elif member.gender == 'Male':
                    total_males += 1
                elif member.gender == 'Female':
                    total_females += 1
        
        # Update event with the calculated totals
        event.total_males = total_males
        event.total_females = total_females
        event.total_children = total_children
        
        # Visitors are added manually in the form
        event.total_visitors = form.total_visitors.data or 0

        db.session.commit()
        flash(f"Attendance recorded for {event.meeting_type}. Total Present: {event.total_present}", "success")
        return redirect(url_for("attendance.list_events"))

    # For GET request, default date to today
    if request.method == "GET":
        form.date.data = datetime.utcnow().date()

    # Get all active members to display in the UI
    members = Member.query.filter_by(membership_status="active").order_by(Member.first_name).all()

    return render_template("attendance/form.html", form=form, members=members)

@attendance_bp.route("/<int:event_id>/delete", methods=["POST"])
@login_required
@role_required(*ALLOWED_ROLES)
def delete_event(event_id):
    event = AttendanceEvent.query.get_or_404(event_id)
    
    # Check password
    password = request.form.get("confirm_password", "")
    if not current_user.check_password(password):
        flash("Incorrect password. The attendance record was not deleted.", "danger")
        return redirect(url_for("attendance.list_events"))

    db.session.delete(event) # Cascade will delete all associated records
    db.session.commit()
    flash(f"Attendance record for {event.date.strftime('%b %d, %Y')} has been deleted.", "info")
    return redirect(url_for("attendance.list_events"))


@attendance_bp.route("/<int:event_id>/edit", methods=["GET", "POST"])
@login_required
@role_required(*ALLOWED_ROLES)
def edit_event(event_id):
    event = AttendanceEvent.query.get_or_404(event_id)
    form = AttendanceEventForm(obj=event)
    
    if form.validate_on_submit():
        # Update meeting details
        event.date = form.date.data
        event.meeting_type = form.meeting_type.data
        event.total_visitors = form.total_visitors.data or 0
        
        # Delete all existing records for this event (simplest way to handle edits)
        AttendanceRecord.query.filter_by(event_id=event.id).delete()
        
        # Re-process the newly checked members
        present_member_ids = request.form.getlist("present_members[]")
        
        total_males = 0
        total_females = 0
        total_children = 0

        for m_id in present_member_ids:
            member = Member.query.get(m_id)
            if member:
                record = AttendanceRecord(
                    event_id=event.id,
                    member_id=member.id,
                    status="present",
                    check_in_time=datetime.utcnow()
                )
                db.session.add(record)
                
                if member.age_group == 'child':
                    total_children += 1
                elif member.gender == 'Male':
                    total_males += 1
                elif member.gender == 'Female':
                    total_females += 1
        
        event.total_males = total_males
        event.total_females = total_females
        event.total_children = total_children

        db.session.commit()
        flash("Attendance updated successfully.", "success")
        return redirect(url_for("attendance.list_events"))

    # For GET request: Get all active members AND the IDs of those already marked present
    members = Member.query.filter_by(membership_status="active").order_by(Member.first_name).all()
    
    # Extract a list of member IDs who are already present
    existing_record_ids = [str(r.member_id) for r in event.records]

    return render_template(
        "attendance/form.html", 
        form=form, 
        members=members, 
        is_edit=True, 
        event=event, 
        existing_record_ids=existing_record_ids
    )