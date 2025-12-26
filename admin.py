from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import app, db
from models import Movie, Actor, Genre, Showing, Theater, User, Booking
from forms import MovieForm, ActorForm, GenreForm, TheaterForm, ShowingForm
from datetime import datetime
import logging

# Admin access check
def admin_required(view_function):
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            flash('Admin access required', 'danger')
            return redirect(url_for('index'))
        return view_function(*args, **kwargs)
    
    # Preserve the original function name
    decorated_function.__name__ = view_function.__name__
    return decorated_function

@app.route('/admin')
@admin_required
def admin_dashboard():
    # Get some basic statistics for the dashboard
    movie_count = db.session.query(Movie).count()
    user_count = db.session.query(User).count()
    booking_count = db.session.query(Booking).count()
    showing_count = db.session.query(Showing).count()
    
    # Get recent bookings
    recent_bookings = db.session.query(Booking).order_by(Booking.booking_time.desc()).limit(5).all()
    
    # Get upcoming showings
    now = datetime.utcnow()
    upcoming_showings = db.session.query(Showing).filter(Showing.showing_time > now).order_by(Showing.showing_time).limit(5).all()
    
    return render_template('admin/dashboard.html', 
                           movie_count=movie_count,
                           user_count=user_count,
                           booking_count=booking_count,
                           showing_count=showing_count,
                           recent_bookings=recent_bookings,
                           upcoming_showings=upcoming_showings)

@app.route('/admin/movies')
@admin_required
def admin_movies():
    movies = db.session.query(Movie).order_by(Movie.title).all()
    return render_template('admin/movies.html', movies=movies)

@app.route('/admin/movies/add', methods=['GET', 'POST'])
@admin_required
def admin_add_movie():
    form = MovieForm()
    
    # Populate the multi-select fields with actors and genres
    form.actor_ids.choices = [(a.id, a.name) for a in db.session.query(Actor).order_by(Actor.name).all()]
    form.genre_ids.choices = [(g.id, g.name) for g in db.session.query(Genre).order_by(Genre.name).all()]
    
    if form.validate_on_submit():
        movie = Movie(
            title=form.title.data,
            description=form.description.data,
            release_date=form.release_date.data,
            duration=form.duration.data,
            poster_url=form.poster_url.data
        )
        
        # Add actors
        for actor_id in form.actor_ids.data:
            actor = db.session.get(Actor, actor_id)
            if actor:
                movie.actors.append(actor)
        
        # Add genres
        for genre_id in form.genre_ids.data:
            genre = db.session.get(Genre, genre_id)
            if genre:
                movie.genres.append(genre)
        
        db.session.add(movie)
        db.session.commit()
        
        flash('Movie added successfully', 'success')
        return redirect(url_for('admin_movies'))
    
    return render_template('admin/movie_form.html', 
                           title='Add Movie',
                           form=form,
                           action='add')

@app.route('/admin/movies/edit/<int:movie_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_movie(movie_id):
    movie = db.session.get(Movie, movie_id)
    if not movie:
        flash('Movie not found', 'danger')
        return redirect(url_for('admin_movies'))
    
    form = MovieForm()
    
    # Populate the multi-select fields with actors and genres
    form.actor_ids.choices = [(a.id, a.name) for a in db.session.query(Actor).order_by(Actor.name).all()]
    form.genre_ids.choices = [(g.id, g.name) for g in db.session.query(Genre).order_by(Genre.name).all()]
    
    if form.validate_on_submit():
        movie.title = form.title.data
        movie.description = form.description.data
        movie.release_date = form.release_date.data
        movie.duration = form.duration.data
        movie.poster_url = form.poster_url.data
        
        # Update actors
        movie.actors = []
        for actor_id in form.actor_ids.data:
            actor = db.session.get(Actor, actor_id)
            if actor:
                movie.actors.append(actor)
        
        # Update genres
        movie.genres = []
        for genre_id in form.genre_ids.data:
            genre = db.session.get(Genre, genre_id)
            if genre:
                movie.genres.append(genre)
        
        db.session.commit()
        
        flash('Movie updated successfully', 'success')
        return redirect(url_for('admin_movies'))
    elif request.method == 'GET':
        # Fill form with existing data
        form.title.data = movie.title
        form.description.data = movie.description
        form.release_date.data = movie.release_date
        form.duration.data = movie.duration
        form.poster_url.data = movie.poster_url
        form.actor_ids.data = [actor.id for actor in movie.actors]
        form.genre_ids.data = [genre.id for genre in movie.genres]
    
    return render_template('admin/movie_form.html', 
                           title='Edit Movie',
                           form=form,
                           action='edit',
                           movie=movie)

@app.route('/admin/movies/delete/<int:movie_id>', methods=['POST'])
@admin_required
def admin_delete_movie(movie_id):
    movie = db.session.get(Movie, movie_id)
    if not movie:
        flash('Movie not found', 'danger')
    else:
        db.session.delete(movie)
        db.session.commit()
        flash('Movie deleted successfully', 'success')
    
    return redirect(url_for('admin_movies'))

# ACTOR MANAGEMENT
@app.route('/admin/actors')
@admin_required
def admin_actors():
    actors = db.session.query(Actor).order_by(Actor.name).all()
    return render_template('admin/actors.html', actors=actors)

@app.route('/admin/actors/add', methods=['GET', 'POST'])
@admin_required
def admin_add_actor():
    form = ActorForm()
    
    if form.validate_on_submit():
        actor = Actor(
            name=form.name.data,
            bio=form.bio.data,
            birth_date=form.birth_date.data
        )
        
        db.session.add(actor)
        db.session.commit()
        
        flash('Actor added successfully', 'success')
        return redirect(url_for('admin_actors'))
    
    return render_template('admin/actor_form.html', 
                           title='Add Actor',
                           form=form,
                           action='add')

@app.route('/admin/actors/edit/<int:actor_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_actor(actor_id):
    actor = db.session.get(Actor, actor_id)
    if not actor:
        flash('Actor not found', 'danger')
        return redirect(url_for('admin_actors'))
    
    form = ActorForm()
    
    if form.validate_on_submit():
        actor.name = form.name.data
        actor.bio = form.bio.data
        actor.birth_date = form.birth_date.data
        
        db.session.commit()
        
        flash('Actor updated successfully', 'success')
        return redirect(url_for('admin_actors'))
    elif request.method == 'GET':
        # Fill form with existing data
        form.name.data = actor.name
        form.bio.data = actor.bio
        form.birth_date.data = actor.birth_date
    
    return render_template('admin/actor_form.html', 
                           title='Edit Actor',
                           form=form,
                           action='edit',
                           actor=actor)

@app.route('/admin/actors/delete/<int:actor_id>', methods=['POST'])
@admin_required
def admin_delete_actor(actor_id):
    actor = db.session.get(Actor, actor_id)
    if not actor:
        flash('Actor not found', 'danger')
    else:
        db.session.delete(actor)
        db.session.commit()
        flash('Actor deleted successfully', 'success')
    
    return redirect(url_for('admin_actors'))

# GENRE MANAGEMENT
@app.route('/admin/genres')
@admin_required
def admin_genres():
    genres = db.session.query(Genre).order_by(Genre.name).all()
    return render_template('admin/genres.html', genres=genres)

@app.route('/admin/genres/add', methods=['GET', 'POST'])
@admin_required
def admin_add_genre():
    form = GenreForm()
    
    if form.validate_on_submit():
        genre = Genre(name=form.name.data)
        
        db.session.add(genre)
        db.session.commit()
        
        flash('Genre added successfully', 'success')
        return redirect(url_for('admin_genres'))
    
    return render_template('admin/genre_form.html', 
                           title='Add Genre',
                           form=form,
                           action='add')

@app.route('/admin/genres/edit/<int:genre_id>', methods=['GET', 'POST'])
@admin_required
def admin_edit_genre(genre_id):
    genre = db.session.get(Genre, genre_id)
    if not genre:
        flash('Genre not found', 'danger')
        return redirect(url_for('admin_genres'))
    
    form = GenreForm()
    
    if form.validate_on_submit():
        genre.name = form.name.data
        
        db.session.commit()
        
        flash('Genre updated successfully', 'success')
        return redirect(url_for('admin_genres'))
    elif request.method == 'GET':
        # Fill form with existing data
        form.name.data = genre.name
    
    return render_template('admin/genre_form.html', 
                           title='Edit Genre',
                           form=form,
                           action='edit',
                           genre=genre)

@app.route('/admin/genres/delete/<int:genre_id>', methods=['POST'])
@admin_required
def admin_delete_genre(genre_id):
    genre = db.session.get(Genre, genre_id)
    if not genre:
        flash('Genre not found', 'danger')
    else:
        db.session.delete(genre)
        db.session.commit()
        flash('Genre deleted successfully', 'success')
    
    return redirect(url_for('admin_genres'))

# THEATER MANAGEMENT
@app.route('/admin/theaters')
@admin_required
def admin_theaters():
    theaters = db.session.query(Theater).order_by(Theater.name).all()
    return render_template('admin/theaters.html', theaters=theaters)

@app.route('/admin/theaters/add', methods=['GET', 'POST'])
@admin_required
def admin_add_theater():
    form = TheaterForm()
    
    if form.validate_on_submit():
        theater = Theater(
            name=form.name.data,
            capacity=form.capacity.data
        )
        
        db.session.add(theater)
        db.session.commit()
        
        flash('Theater added successfully', 'success')
        return redirect(url_for('admin_theaters'))
    
    return render_template('admin/theater_form.html', 
                           title='Add Theater',
                           form=form,
                           action='add')

# SHOWING MANAGEMENT
@app.route('/admin/showings')
@admin_required
def admin_showings():
    showings = db.session.query(Showing).join(Movie).order_by(Showing.showing_time).all()
    return render_template('admin/showings.html', showings=showings)

@app.route('/admin/showings/add', methods=['GET', 'POST'])
@admin_required
def admin_add_showing():
    form = ShowingForm()
    
    # Populate the select fields
    form.movie_id.choices = [(m.id, m.title) for m in db.session.query(Movie).order_by(Movie.title).all()]
    form.theater_id.choices = [(t.id, t.name) for t in db.session.query(Theater).order_by(Theater.name).all()]
    
    if form.validate_on_submit():
        try:
            theater = db.session.get(Theater, form.theater_id.data)
            capacity = theater.capacity if theater else 0
            
            showing = Showing(
                movie_id=form.movie_id.data,
                theater_id=form.theater_id.data,
                showing_time=form.showing_time.data,
                price=form.price.data,
                available_seats=capacity
            )
            
            db.session.add(showing)
            db.session.commit()
            
            # Double-check that available_seats was set correctly
            # In case the trigger didn't work in PostgreSQL
            if showing.available_seats != capacity:
                showing.available_seats = capacity
                db.session.commit()
                
        except Exception as e:
            db.session.rollback()
            app.logger.error(f"Error creating showing: {str(e)}")
            flash(f'Error creating showing: {str(e)}', 'danger')
            return render_template('admin/showing_form.html', 
                                  title='Add Showing',
                                  form=form,
                                  action='add')
        
        flash('Showing added successfully', 'success')
        return redirect(url_for('admin_showings'))
    
    return render_template('admin/showing_form.html', 
                           title='Add Showing',
                           form=form,
                           action='add')

@app.route('/admin/showings/delete/<int:showing_id>', methods=['POST'])
@admin_required
def admin_delete_showing(showing_id):
    showing = db.session.get(Showing, showing_id)
    if not showing:
        flash('Showing not found', 'danger')
    else:
        db.session.delete(showing)
        db.session.commit()
        flash('Showing deleted successfully', 'success')
    
    return redirect(url_for('admin_showings'))

# USER MANAGEMENT
@app.route('/admin/users')
@admin_required
def admin_users():
    users = db.session.query(User).order_by(User.username).all()
    return render_template('admin/users.html', users=users)

@app.route('/admin/users/toggle_admin/<int:user_id>', methods=['POST'])
@admin_required
def admin_toggle_admin(user_id):
    user = db.session.get(User, user_id)
    if not user:
        flash('User not found', 'danger')
    else:
        # Don't allow removing admin from yourself
        if user.id == current_user.id:
            flash('Cannot remove admin privileges from yourself', 'danger')
        else:
            user.is_admin = not user.is_admin
            db.session.commit()
            flash(f'Admin status toggled for {user.username}', 'success')
    
    return redirect(url_for('admin_users'))

# BOOKING MANAGEMENT
@app.route('/admin/bookings')
@admin_required
def admin_bookings():
    bookings = db.session.query(Booking).join(User).join(Showing).join(Movie).order_by(Booking.booking_time.desc()).all()
    return render_template('admin/bookings.html', bookings=bookings)

@app.route('/admin/bookings/cancel/<int:booking_id>', methods=['POST'])
@admin_required
def admin_cancel_booking(booking_id):
    booking = db.session.get(Booking, booking_id)
    if not booking:
        flash('Booking not found', 'danger')
    else:
        # Update booking directly (PostgreSQL may not have the stored procedure)
        booking.status = 'cancelled'
        
        # If there's a trigger or we need to update available seats manually
        showing = booking.showing
        if showing:
            showing.available_seats += booking.num_seats
        db.session.commit()
        
        flash('Booking cancelled successfully', 'success')
    
    return redirect(url_for('admin_bookings'))
