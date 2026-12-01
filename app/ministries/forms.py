from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, BooleanField, SubmitField, IntegerField, FloatField, SelectField
from wtforms.validators import DataRequired, Optional, Length

class MinistryForm(FlaskForm):
    name = StringField("Name", validators=[DataRequired(), Length(max=120)])
    category = StringField("Category", validators=[Optional(), Length(max=80)])
    description = TextAreaField("Description", validators=[Optional()])
    meeting_day = StringField("Meeting Day", validators=[Optional(), Length(max=30)])
    is_active = BooleanField("Active", default=True)
    submit = SubmitField("Save Ministry")


class MinistryReportForm(FlaskForm):
    reporting_month = StringField(
        "Reporting Month (YYYY-MM)", 
        validators=[DataRequired(), Length(min=7, max=7)],
        description="Format: 2026-12"
    )
    
    meetings_held = IntegerField("Meetings Held", validators=[DataRequired()])
    total_attendance = IntegerField("Total Attendance", validators=[DataRequired()])
    average_attendance = IntegerField("Average Attendance", validators=[DataRequired()])

    souls_won = IntegerField("Souls Won", validators=[DataRequired()])
    souls_retained = IntegerField("Souls Retained", validators=[DataRequired()])
    water_baptized = IntegerField("Water Baptized", validators=[DataRequired()])
    mentors_assigned = IntegerField("Mentors Assigned", validators=[DataRequired()])
    new_converts_class = IntegerField("Completed New Converts Class", validators=[DataRequired()])
    integrated_into_ministry = IntegerField("Integrated into Ministry", validators=[DataRequired()])

    activities_description = TextAreaField("Activities & Impact", validators=[Optional()])

    total_offering = FloatField("Total Offering (GH₵)", validators=[DataRequired()])
    other_income = FloatField("Other Income (GH₵)", validators=[Optional()])
    total_expenditure = FloatField("Total Expenditure (GH₵)", validators=[DataRequired()])

    challenges = TextAreaField("Challenges", validators=[Optional()])
    planned_activities = TextAreaField("Plans for Next Month", validators=[Optional()])
    target_souls = IntegerField("Target Souls for Next Month", validators=[Optional()])
    projected_attendance_growth = IntegerField("Projected Attendance Growth", validators=[Optional()])

    submit = SubmitField("Submit Report")