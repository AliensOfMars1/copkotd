from datetime import datetime
from app.extensions import db


class AttendanceEvent(db.Model):
    """Represents a specific meeting/service (e.g., Sunday Service on Dec 6th)."""
    __tablename__ = "attendance_events"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.Date, nullable=False, index=True)
    meeting_type = db.Column(db.String(50), nullable=False, index=True) 
    # e.g., "Sunday Service", "Bible Study", "Youth Meeting", "Prayer Meeting"
    
    # Aggregate Totals (For quick EOY reporting)
    total_males = db.Column(db.Integer, default=0)
    total_females = db.Column(db.Integer, default=0)
    total_children = db.Column(db.Integer, default=0)
    total_visitors = db.Column(db.Integer, default=0)
    
    # Audit
    created_by = db.Column(db.Integer, db.ForeignKey("users.id"))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationship to individual records
    records = db.relationship("AttendanceRecord", backref="event", lazy="dynamic", cascade="all, delete-orphan")

    @property
    def total_present(self):
        return self.total_males + self.total_females + self.total_children + self.total_visitors

    def __repr__(self):
        return f"<AttendanceEvent {self.meeting_type} - {self.date}>"


class AttendanceRecord(db.Model):
    """Represents an individual member's presence at an event."""
    __tablename__ = "attendance_records"

    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("attendance_events.id", ondelete="CASCADE"), nullable=False)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    
    status = db.Column(db.String(20), default="present") # present, absent, excused
    
    # For future ZKTeco integration: store the exact timestamp the finger was scanned
    check_in_time = db.Column(db.DateTime, nullable=True) 

    def __repr__(self):
        return f"<AttendanceRecord Member:{self.member_id} Event:{self.event_id}>"