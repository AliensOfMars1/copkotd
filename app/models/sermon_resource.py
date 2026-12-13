from datetime import datetime
from app.extensions import db

class SermonResource(db.Model):
    __tablename__ = "sermon_resources"

    id = db.Column(db.Integer, primary_key=True)
    sermon_id = db.Column(db.Integer, db.ForeignKey("homepage_content.id", ondelete="CASCADE"), nullable=False)
    
    title = db.Column(db.String(120), nullable=False) # e.g., "Presentation Slides", "Audio Recording"
    resource_type = db.Column(db.String(50), nullable=False) # PPTX, PDF, MP3, DOCX, etc.
    file_url = db.Column(db.String(500), nullable=False)
    public_id = db.Column(db.String(300)) # For Cloudinary deletion
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<SermonResource {self.title} ({self.resource_type})>"