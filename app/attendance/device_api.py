from datetime import datetime
from flask import Blueprint, request, Response, current_app
from app.extensions import db
from app.models.attendance import AttendanceEvent, AttendanceRecord
from app.models.member import Member

device_api_bp = Blueprint("device_api", __name__)

@device_api_bp.route("/iclock/cdata", methods=["GET", "POST"])
def zkteco_push():
    """
    This is the endpoint the ZKTeco MB460 Plus will hit.
    It sends data in the format: PIN \t TIMESTAMP \t STATUS \t VERIFY_MODE
    """
    if request.method == "GET":
        # The device first does a handshake to get the server time and options
        # Standard ZKTeco response for handshake
        return Response("GET OPTION FROM: {serial}\nOK", mimetype="text/plain")

    if request.method == "POST":
        # The device is pushing actual attendance logs
        payload = request.data.decode('utf-8')
        lines = payload.strip().split('\n')
        
        # Find or create today's event (assuming this is for a Sunday Service)
        # NOTE: In production, you might want to map this based on the time of day
        today = datetime.utcnow().date()
        event = AttendanceEvent.query.filter_by(date=today, meeting_type="Sunday Service").first()
        if not event:
            event = AttendanceEvent(date=today, meeting_type="Sunday Service")
            db.session.add(event)
            db.session.flush()

        processed_count = 0
        for line in lines:
            if not line.strip():
                continue
            parts = line.split('\t')
            if len(parts) >= 2:
                device_pin = parts[0] # The ID assigned on the scanner
                timestamp_str = parts[1] # e.g., "2026-12-06 08:00:00"
                
                # In a full implementation, you would match this PIN to a Member
                # For now, we just log that the scanner hit the server
                # member = Member.query.filter_by(device_user_id=device_pin).first()
                # if member:
                #     record = AttendanceRecord(event_id=event.id, member_id=member.id, status="present", check_in_time=datetime.strptime(timestamp_str, "%Y-%m-%d %H:%M:%S"))
                #     db.session.add(record)
                #     processed_count += 1
                
                processed_count += 1

        db.session.commit()
        
        # CRITICAL: ZKTeco requires exactly this response format. 
        # If you return just "200 OK", the device will send the data infinitely.
        return Response(f"OK: {processed_count}", mimetype="text/plain")