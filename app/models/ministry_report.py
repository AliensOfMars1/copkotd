from datetime import datetime
from app.extensions import db


class MinistryReport(db.Model):
    __tablename__ = "ministry_reports"

    id = db.Column(db.Integer, primary_key=True)
    ministry_id = db.Column(db.Integer, db.ForeignKey("ministries.id", ondelete="CASCADE"), nullable=False)
    
    # Format: "2026-12" (Year-Month)
    reporting_month = db.Column(db.String(7), nullable=False, index=True)

    # ── Section 1: Meetings & Attendance ────────────────────
    meetings_held = db.Column(db.Integer, default=0)
    total_attendance = db.Column(db.Integer, default=0)
    average_attendance = db.Column(db.Integer, default=0)

    # ── Section 2: Evangelism & Discipleship ────────────────
    souls_won = db.Column(db.Integer, default=0)
    souls_retained = db.Column(db.Integer, default=0)
    water_baptized = db.Column(db.Integer, default=0)
    mentors_assigned = db.Column(db.Integer, default=0)
    new_converts_class = db.Column(db.Integer, default=0)
    integrated_into_ministry = db.Column(db.Integer, default=0)

    # ── Section 3: Activities ───────────────────────────────
    activities_description = db.Column(db.Text)

    # ── Section 4: Financial ────────────────────────────────
    total_offering = db.Column(db.Float, default=0.0)
    other_income = db.Column(db.Float, default=0.0)
    total_expenditure = db.Column(db.Float, default=0.0)
    balance = db.Column(db.Float, default=0.0)

    # ── Section 5 & 6: Challenges & Plans ───────────────────
    challenges = db.Column(db.Text)
    planned_activities = db.Column(db.Text)
    target_souls = db.Column(db.Integer, default=0)
    projected_attendance_growth = db.Column(db.Integer, default=0)

    # ── Workflow ────────────────────────────────────────────
    status = db.Column(db.String(20), default="draft", index=True) # draft | submitted | approved | rejected
    submitted_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    submitted_at = db.Column(db.DateTime)
    
    reviewed_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    reviewed_at = db.Column(db.DateTime)
    review_notes = db.Column(db.Text)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    ministry = db.relationship("Ministry", backref=db.backref("reports", lazy="dynamic"))
    submitter = db.relationship("User", foreign_keys=[submitted_by])
    reviewer = db.relationship("User", foreign_keys=[reviewed_by])

    def __repr__(self):
        return f"<MinistryReport {self.ministry.name} - {self.reporting_month}>"