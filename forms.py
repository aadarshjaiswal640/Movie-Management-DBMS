from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, BooleanField, TextAreaField, DateField
from wtforms import IntegerField, SelectField, SelectMultipleField, FloatField, DateTimeField, HiddenField
from wtforms.validators import DataRequired, Email, EqualTo, Length, ValidationError, Optional
from models import User
from app import db
from datetime import date

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Repeat Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')
    
    def validate_username(self, username):
        user = db.session.query(User).filter_by(username=username.data).first()
        if user is not None:
            raise ValidationError('Please use a different username.')
    
    def validate_email(self, email):
        user = db.session.query(User).filter_by(email=email.data).first()
        if user is not None:
            raise ValidationError('Please use a different email address.')

class MovieForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired(), Length(max=120)])
    description = TextAreaField('Description')
    release_date = DateField('Release Date', validators=[Optional()])
    duration = IntegerField('Duration (minutes)', validators=[DataRequired()])
    poster_url = StringField('Poster URL', validators=[Optional(), Length(max=255)])
    actor_ids = SelectMultipleField('Actors', coerce=int)
    genre_ids = SelectMultipleField('Genres', coerce=int)
    submit = SubmitField('Save Movie')
    
    def validate_poster_url(self, poster_url):
        if poster_url.data:
            # Basic URL validation
            if not (poster_url.data.startswith('http://') or poster_url.data.startswith('https://')):
                raise ValidationError('Poster URL must start with http:// or https://')

class ActorForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=100)])
    bio = TextAreaField('Biography')
    birth_date = DateField('Birth Date', validators=[Optional()])
    submit = SubmitField('Save Actor')

class GenreForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=50)])
    submit = SubmitField('Save Genre')

class TheaterForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired(), Length(max=100)])
    capacity = IntegerField('Capacity', validators=[DataRequired()])
    submit = SubmitField('Save Theater')

class ShowingForm(FlaskForm):
    movie_id = SelectField('Movie', coerce=int, validators=[DataRequired()])
    theater_id = SelectField('Theater', coerce=int, validators=[DataRequired()])
    showing_time = DateTimeField('Showing Time', format='%Y-%m-%dT%H:%M', validators=[DataRequired()])
    price = FloatField('Ticket Price', validators=[DataRequired()])
    submit = SubmitField('Save Showing')

class BookingForm(FlaskForm):
    showing_id = HiddenField('Showing ID', validators=[DataRequired()])
    num_seats = IntegerField('Number of Seats', validators=[DataRequired()])
    seat_numbers = StringField('Seat Numbers', validators=[DataRequired()])
    submit = SubmitField('Confirm Booking')
