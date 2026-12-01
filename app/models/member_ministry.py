from datetime import datetime
from app.extensions import db


class MemberMinistry(db.Model):
    __tablename__ = "member_ministries"

    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey("members.id", ondelete="CASCADE"), nullable=False)
    ministry_id = db.Column(db.Integer, db.ForeignKey("ministries.id", ondelete="CASCADE"), nullable=False)
    
    role = db.Column(db.String(80), default="Member")  # e.g., "Member", "Assistant Leader"
    joined_at = db.Column(db.Date, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True, nullable=False)

    # Relationships
    member = db.relationship("Member", backref=db.backref("ministries", lazy="dynamic", cascade="all, delete-orphan"))
    ministry = db.relationship("Ministry", backref=db.backref("members", lazy="dynamic", cascade="all, delete-orphan"))

    def __repr__(self):
        return f"<MemberMinistry {self.member.first_name} - {self.ministry.name}>"