from flask_wtf import FlaskForm
from wtforms import DateField, SelectField, IntegerField, SubmitField
from wtforms.validators import DataRequired, Optional

class AttendanceEventForm(FlaskForm):
    date = DateField("Date of Meeting", validators=[DataRequired()])
    
    meeting_type = SelectField(
        "Meeting Type",
        choices=[
            ("Sunday Service", "Sunday Service"),
            ("Mid-Week Service", "Mid-Week Service"),
            ("Communion Service", "Communion Service"),
            ("Bible Study", "Bible Study"),
            ("Prayer Meeting", "Prayer Meeting"),
            ("Youth Meeting", "Youth Meeting"),
            ("Evangelism", "Evangelism"),
            ("Other", "Other"),
        ],
        validators=[DataRequired()]
    )
    
    total_visitors = IntegerField("Number of Visitors (Manual entry)", default=0, validators=[Optional()])
    
    submit = SubmitField("Save Attendance")