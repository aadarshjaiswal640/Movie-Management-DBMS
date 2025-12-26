from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import current_user, login_required
from app import app, db
from models import Movie, Actor, Genre, Showing, Booking, Theater
from forms import MovieForm, BookingForm
from datetime import datetime, timedelta
import logging

@app.route('/')
def index():
    # Get upcoming showings for the next 7 days
    now = datetime.utcnow()
    week_later = now + timedelta(days=7)
    upcoming_showings = db.session.query(Showing).join(Movie).filter(
        Showing.showing_time.between(now, week_later)
    ).order_by(Showing.showing_time).limit(6).all()
    
    # Get newest movies
    new_movies = db.session.query(Movie).order_by(Movie.release_date.desc()).limit(4).all()
    
    return render_template('index.html', 
                          upcoming_showings=upcoming_showings,
                          new_movies=new_movies)

@app.route('/movies')
def movie_list():
    page = request.args.get('page', 1, type=int)
    per_page = 12
    
    # Get filter parameters
    genre_filter = request.args.get('genre', type=int)
    search_query = request.args.get('search', '')
    
    # Build query
    query = db.session.query(Movie)
    
    if genre_filter:
        query = query.join(Movie.genres).filter(Genre.id == genre_filter)
        
    if search_query:
        query = query.filter(Movie.title.ilike(f'%{search_query}%'))
    
    # Execute paginated query
    movies = query.order_by(Movie.title).paginate(page=page, per_page=per_page)
    
    # Get all genres for the filter dropdown
    genres = db.session.query(Genre).order_by(Genre.name).all()
    
    return render_template('movie_list.html', 
                          movies=movies,
                          genres=genres,
                          current_genre=genre_filter,
                          search_query=search_query)

@app.route('/movies/<int:movie_id>')
def movie_detail(movie_id):
    movie = db.session.get(Movie, movie_id)
    if not movie:
        flash('Movie not found', 'danger')
        return redirect(url_for('movie_list'))
    
    # Get upcoming showings for this movie
    now = datetime.utcnow()
    upcoming_showings = db.session.query(Showing).filter(
        Showing.movie_id == movie_id,
        Showing.showing_time > now
    ).order_by(Showing.showing_time).all()
    
    return render_template('movie_detail.html', 
                          movie=movie,
                          upcoming_showings=upcoming_showings)

@app.route('/showing/<int:showing_id>')
def showing_detail(showing_id):
    showing = db.session.get(Showing, showing_id)
    if not showing:
        flash('Showing not found', 'danger')
        return redirect(url_for('index'))
    
    form = BookingForm()
    form.showing_id.data = showing_id
    
    return render_template('booking.html', 
                          showing=showing,
                          form=form)

@app.route('/theater/<int:theater_id>/seats')
def theater_seats(theater_id):
    theater = db.session.get(Theater, theater_id)
    if not theater:
        return jsonify({'error': 'Theater not found'}), 404
    
    showing_id = request.args.get('showing_id', type=int)
    showing = db.session.get(Showing, showing_id)
    if not showing:
        return jsonify({'error': 'Showing not found'}), 404
    
    # Get all booked seats for this showing
    booked_seats = []
    bookings = db.session.query(Booking).filter(Booking.showing_id == showing_id).all()
    for booking in bookings:
        if booking.seat_numbers:
            booked_seats.extend(booking.seat_numbers.split(','))
    
    # Generate seat map
    rows = 10  # Assume 10 rows
    seats_per_row = theater.capacity // rows
    seat_map = []
    
    for row_idx in range(rows):
        row = []
        row_letter = chr(65 + row_idx)  # A, B, C, etc.
        for seat_idx in range(seats_per_row):
            seat_number = f"{row_letter}{seat_idx+1}"
            seat = {
                "id": seat_number,
                "row": row_letter,
                "number": seat_idx+1,
                "status": "booked" if seat_number in booked_seats else "available"
            }
            row.append(seat)
        seat_map.append(row)
    
    return jsonify({
        "theater": {
            "id": theater.id,
            "name": theater.name,
            "capacity": theater.capacity
        },
        "showing": {
            "id": showing.id,
            "movie_title": showing.movie.title,
            "time": showing.showing_time.strftime("%Y-%m-%d %H:%M"),
            "available_seats": showing.available_seats
        },
        "seat_map": seat_map
    })
