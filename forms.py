from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, SelectField, SubmitField, PasswordField
from wtforms.validators import DataRequired, Email, Length, NumberRange

class StudentForm(FlaskForm):
    parent_fullname = StringField('Parent Full Name', validators=[DataRequired(), Length(max=100)])
    parent_email = StringField('Parent Email', validators=[DataRequired(), Email()])
    parent_phone = StringField('Parent Phone', validators=[DataRequired(), Length(max=20)])
    relationship = SelectField('Relationship', choices=[
        ('Father', 'Father'),
        ('Mother', 'Mother'),
        ('Guardian', 'Guardian'),
        ('Other', 'Other')
    ], validators=[DataRequired()])
    child_fullname = StringField('Child Full Name', validators=[DataRequired(), Length(max=100)])
    child_age = IntegerField('Child Age', validators=[DataRequired(), NumberRange(min=1, max=18)])
    child_class = StringField('Class', validators=[DataRequired(), Length(max=20)])
    stream = StringField('Stream', validators=[DataRequired(), Length(max=20)])
    submit = SubmitField('Save Student')

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')