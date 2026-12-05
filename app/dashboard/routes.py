from datetime import datetime

from flask import Blueprint, render_template
from flask_login import login_required, current_user
from app.auth.decorators import role_required
from app.utils.roles import Role
from app.utils.birthdays import (
    get_upcoming_birthdays,
    get_todays_birthdays,
    days_until_birthday,
)

dashboard_bp = Blueprint("dashboard", __name__, url_prefix="/dashboard")


# ── Super Admin ────────────────────────────────────────────
@dashboard_bp.route("/super-admin")
@login_required
@role_required(Role.SUPER_ADMIN)
def super_admin():
    from app.models.member import Member
    from app.models.user import User
    from app.models.ministry import Ministry
    from app.models.attendance import AttendanceEvent, AttendanceRecord

    stats = {
        "total_members": Member.query.count(),
        "active_members": Member.query.filter_by(membership_status="active").count(),
        "total_staff": User.query.filter_by(is_active=True).count(),
        "total_ministries": Ministry.query.filter_by(is_active=True).count(),
    }
    recent = Member.query.order_by(Member.created_at.desc()).limit(5).all()
    todays_bdays = get_todays_birthdays()
    upcoming_bdays = get_upcoming_birthdays(days_ahead=7)
    
    # Calculate Missing Members (Last 3 Sundays)
    missing_members = []
    recent_sundays = AttendanceEvent.query.filter(
        AttendanceEvent.meeting_type.like('%Sunday%')
    ).order_by(AttendanceEvent.date.desc()).limit(3).all()
    
    if len(recent_sundays) == 3:
        present_ids = set()
        for event in recent_sundays:
            records = AttendanceRecord.query.filter_by(event_id=event.id, status='present').all()
            for r in records:
                present_ids.add(r.member_id)
        
        active_members = Member.query.filter_by(membership_status="active").all()
        missing_members = [m for m in active_members if m.id not in present_ids]

    return render_template(
        "dashboard/super_admin.html",
        stats=stats,
        recent=recent,
        todays_birthdays=todays_bdays,
        upcoming_birthdays=upcoming_bdays,
        missing_members=missing_members,
        days_until=days_until_birthday,
        now=datetime.utcnow(),
    )


# ── Admin ──────────────────────────────────────────────────
@dashboard_bp.route("/admin")
@login_required
@role_required(Role.ADMIN, Role.SUPER_ADMIN)
def admin():
    from app.models.member import Member
    from app.models.ministry import Ministry
    from app.models.family import Family
    from app.models.attendance import AttendanceEvent, AttendanceRecord

    stats = {
        "total_members": Member.query.count(),
        "active_members": Member.query.filter_by(membership_status="active").count(),
        "total_families": Family.query.filter_by(is_active=True).count(),
        "total_ministries": Ministry.query.filter_by(is_active=True).count(),
    }
    recent = Member.query.order_by(Member.created_at.desc()).limit(5).all()
    upcoming_bdays = get_upcoming_birthdays(days_ahead=7)

    # Calculate Missing Members (Last 3 Sundays)
    missing_members = []
    recent_sundays = AttendanceEvent.query.filter(
        AttendanceEvent.meeting_type.like('%Sunday%')
    ).order_by(AttendanceEvent.date.desc()).limit(3).all()
    
    if len(recent_sundays) == 3:
        present_ids = set()
        for event in recent_sundays:
            records = AttendanceRecord.query.filter_by(event_id=event.id, status='present').all()
            for r in records:
                present_ids.add(r.member_id)
        
        active_members = Member.query.filter_by(membership_status="active").all()
        missing_members = [m for m in active_members if m.id not in present_ids]

    return render_template(
        "dashboard/admin.html",
        stats=stats,
        recent=recent,
        upcoming_birthdays=upcoming_bdays,
        missing_members=missing_members,
        days_until=days_until_birthday,
        now=datetime.utcnow(),
    )


# ── Records Officer ────────────────────────────────────────
@dashboard_bp.route("/records-officer")
@login_required
@role_required(Role.RECORDS_OFFICER, Role.SUPER_ADMIN)
def records_officer():
    from app.models.member import Member
    from app.models.family import Family

    # "Incomplete" = member rows missing a phone or a DOB
    incomplete = Member.query.filter(
        (Member.phone == None) | (Member.date_of_birth == None)
    ).count()

    stats = {
        "total_members": Member.query.count(),
        "active_members": Member.query.filter_by(membership_status="active").count(),
        "total_families": Family.query.filter_by(is_active=True).count(),
        "incomplete": incomplete,
    }
    recent = Member.query.order_by(Member.created_at.desc()).limit(5).all()

    return render_template(
        "dashboard/records_officer.html",
        stats=stats,
        recent=recent,
        now=datetime.utcnow(),
    )


# ── Communications Officer ─────────────────────────────────
@dashboard_bp.route("/communications-officer")
@login_required
@role_required(Role.COMMUNICATIONS_OFFICER, Role.SUPER_ADMIN)
def communications_officer():
    from app.models.homepage import HomepageContent
    from app.models.gallery import GalleryPhoto

    now_dt = datetime.utcnow()

    announcements = (
        HomepageContent.query
        .filter_by(content_type="announcement", is_published=True)
        .order_by(HomepageContent.created_at.desc())
        .limit(5)
        .all()
    )

    live_events = (
        HomepageContent.query
        .filter_by(content_type="event", is_published=True)
        .filter((HomepageContent.expires_at == None) | (HomepageContent.expires_at > now_dt))
        .count()
    )

    stats = {
        "announcements": HomepageContent.query.filter_by(
            content_type="announcement", is_published=True
        ).count(),
        "events": live_events,
        "photos": GalleryPhoto.query.filter_by(is_published=True).count(),
        "has_sermon": HomepageContent.query.filter_by(
            content_type="sermon", is_published=True
        ).first() is not None,
    }

    return render_template(
        "dashboard/communications_officer.html",
        stats=stats,
        announcements=announcements,
        now=now_dt,
    )


# ── Financial Officer (placeholder) ────────────────────────
@dashboard_bp.route("/financial-officer")
@login_required
@role_required(Role.FINANCIAL_OFFICER, Role.SUPER_ADMIN)
def financial_officer():
    return render_template(
        "dashboard/financial_officer.html",
        now=datetime.utcnow(),
    )


# ── Compliance Officer ─────────────────────────────────────
@dashboard_bp.route("/compliance-officer")
@login_required
@role_required(Role.COMPLIANCE_OFFICER, Role.SUPER_ADMIN)
def compliance_officer():
    from app.models.ministry_report import MinistryReport
    
    # Fetch all reports, newest first
    all_reports = MinistryReport.query.order_by(MinistryReport.submitted_at.desc()).all()
    
    # Calculate stats
    pending_reports = [r for r in all_reports if r.status == 'submitted']
    approved_this_month = sum(1 for r in all_reports if r.status == 'approved' and r.reviewed_at and r.reviewed_at.month == datetime.utcnow().month)
    
    stats = {
        "pending_count": len(pending_reports),
        "total_approved": sum(1 for r in all_reports if r.status == 'approved'),
        "rejected_count": sum(1 for r in all_reports if r.status == 'rejected'),
    }
    
    return render_template(
        "dashboard/compliance_officer.html",
        pending_reports=pending_reports,
        stats=stats,
        now=datetime.utcnow(),
    )


# ── Data Officer ───────────────────────────────────────────
@dashboard_bp.route("/data-officer")
@login_required
@role_required(Role.DATA_OFFICER, Role.SUPER_ADMIN)
def data_officer():
    from app.models.member import Member
    from app.models.ministry_report import MinistryReport
    from app.models.attendance import AttendanceEvent, AttendanceRecord

    # Fetch all active members
    members = Member.query.filter_by(membership_status="active").all()
    total_members = len(members)
    
    # ── Demographics ──
    children = sum(1 for m in members if m.age_group == 'child')
    teenagers = sum(1 for m in members if m.age_group == 'teenager')
    young_adults = sum(1 for m in members if m.age_group == 'young_adult')
    adults = sum(1 for m in members if m.age_group == 'other_adult')
    unknown_age = sum(1 for m in members if m.age_group == 'unknown')
    males = sum(1 for m in members if m.gender == 'Male')
    females = sum(1 for m in members if m.gender == 'Female')
    unknown_gender = total_members - (males + females)

    # ── Ministry Reports ──
    now = datetime.utcnow()
    current_year_str = str(now.year)
    current_year_int = now.year
    approved_reports = MinistryReport.query.filter(
        MinistryReport.status == 'approved',
        MinistryReport.reporting_month.startswith(current_year_str)
    ).all()
    total_souls = sum(r.souls_won for r in approved_reports)
    total_baptized = sum(r.water_baptized for r in approved_reports)

    # ── Attendance Stats ──
    sunday_events = AttendanceEvent.query.filter(
        AttendanceEvent.meeting_type.like('%Sunday%'),
        AttendanceEvent.date >= datetime(current_year_int, 1, 1).date()
    ).order_by(AttendanceEvent.date.desc()).all()
    
    midweek_events = AttendanceEvent.query.filter(
        AttendanceEvent.meeting_type.in_(['Mid-Week Service', 'Bible Study', 'Prayer Meeting']),
        AttendanceEvent.date >= datetime(current_year_int, 1, 1).date()
    ).all()

    def calculate_avg(events):
        if not events: return 0
        return round(sum(e.total_present for e in events) / len(events))

    # ── MISSING PERSON ANALYTICS ──
    # Get the last 3 Sunday services
    recent_sundays = sunday_events[:3]
    missing_members = []
    
    if len(recent_sundays) >= 3:
        # Get a set of member IDs who were present in those last 3 Sundays
        present_ids = set()
        for event in recent_sundays:
            records = AttendanceRecord.query.filter_by(event_id=event.id, status='present').all()
            for r in records:
                present_ids.add(r.member_id)
        
        # Find active members who are NOT in that present_ids set
        for m in members:
            if m.id not in present_ids:
                missing_members.append(m)

    stats = {
        "total_members": total_members,
        "children": children, "teenagers": teenagers, "young_adults": young_adults,
        "adults": adults, "unknown_age": unknown_age,
        "males": males, "females": females, "unknown_gender": unknown_gender,
        "total_souls": total_souls, "total_baptized": total_baptized,
        "approved_reports_count": len(approved_reports),
        "sunday_count": len(sunday_events), "sunday_avg": calculate_avg(sunday_events),
        "midweek_count": len(midweek_events), "midweek_avg": calculate_avg(midweek_events),
        "missing_members": missing_members, # Pass to template
    }

    return render_template(
        "dashboard/data_officer.html",
        stats=stats,
        missing_members=missing_members,
        now=now,
    )

# ── Programs Officer (placeholder) ─────────────────────────
@dashboard_bp.route("/programs-officer")
@login_required
@role_required(Role.PROGRAMS_OFFICER, Role.SUPER_ADMIN)
def programs_officer():
    return render_template(
        "dashboard/programs_officer.html",
        now=datetime.utcnow(),
    )


# ── Ministry Leader  ──────────────────────────
@dashboard_bp.route("/ministry-leader")
@login_required
@role_required(Role.MINISTRY_LEADER, Role.SUPER_ADMIN)
def ministry_leader():
    from app.models.ministry_report import MinistryReport
    
    # Fetch reports for this specific ministry
    reports = []
    if current_user.ministry_id:
        reports = MinistryReport.query.filter_by(
            ministry_id=current_user.ministry_id
        ).order_by(MinistryReport.reporting_month.desc()).limit(5).all()

    # Calculate stats
    total_reports = len(reports)
    approved_reports = sum(1 for r in reports if r.status == 'approved')
    pending_reports = sum(1 for r in reports if r.status == 'submitted')

    stats = {
        "total_reports": total_reports,
        "approved": approved_reports,
        "pending": pending_reports,
    }

    return render_template(
        "dashboard/ministry_leader.html",
        reports=reports,
        stats=stats,
        now=datetime.utcnow(),
    )


# ── Health Officer ─────────────────────────────────────────
@dashboard_bp.route("/health-officer")
@login_required
@role_required(Role.HEALTH_OFFICER, Role.SUPER_ADMIN)
def health_officer():
    from app.models.health import HealthArticle
    articles = HealthArticle.query.order_by(HealthArticle.created_at.desc()).all()
    stats = {
        "total": len(articles),
        "published": sum(1 for a in articles if a.is_published),
        "drafts": sum(1 for a in articles if not a.is_published),
    }
    return render_template(
        "dashboard/health_officer.html",
        articles=articles,
        stats=stats,
        now=datetime.utcnow(),
    )