from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import app, db
from models import Booking, Showing, Movie, Theater
from forms import BookingForm
from sqlalchemy import text
import logging

@app.route('/book', methods=['POST'])
@login_required
def book_tickets():
    form = BookingForm()
    
    if form.validate_on_submit():
        showing_id = form.showing_id.data
        num_seats = form.num_seats.data
        seat_numbers = form.seat_numbers.data
        
        showing = db.session.get(Showing, showing_id)
        if not showing:
            flash('Showing not found', 'danger')
            return redirect(url_for('index'))
        
        if showing.available_seats < num_seats:
            flash('Not enough available seats', 'danger')
            return redirect(url_for('showing_detail', showing_id=showing_id))
        
        # Calculate total price
        total_price = showing.price * num_seats
        
        try:
            # Create booking directly (PostgreSQL compatibility)
            booking = Booking(
                user_id=current_user.id,
                showing_id=showing_id,
                num_seats=num_seats,
                total_price=total_price,
                seat_numbers=seat_numbers,
                status='active'
            )
            
            # Update available seats
            showing.available_seats -= num_seats
            
            db.session.add(booking)
            db.session.commit()
            flash('Booking confirmed!', 'success')
            return redirect(url_for('profile'))
            
        except Exception as e:
            db.session.rollback()
            logging.error(f"Booking error: {str(e)}")
            flash('An error occurred during booking. Please try again.', 'danger')
            return redirect(url_for('showing_detail', showing_id=showing_id))
    
    # Form validation failed
    for field, errors in form.errors.items():
        for error in errors:
            flash(f"{getattr(form, field).label.text}: {error}", 'danger')
    
    return redirect(url_for('showing_detail', showing_id=form.showing_id.data))

@app.route('/bookings/<int:booking_id>/cancel', methods=['POST'])
@login_required
def cancel_booking(booking_id):
    booking = db.session.get(Booking, booking_id)
    
    if not booking:
        flash('Booking not found', 'danger')
        return redirect(url_for('profile'))
    
    # Check if this is the user's booking
    if booking.user_id != current_user.id and not current_user.is_admin:
        flash('Not authorized', 'danger')
        return redirect(url_for('profile'))
    
    try:
        # Update booking status directly
        if booking.status == 'active':
            # Get the showing before we change the status
            showing = booking.showing
            
            # Update booking status
            booking.status = 'cancelled'
            
            # Update available seats
            if showing:
                showing.available_seats += booking.num_seats
            
            db.session.commit()
        flash('Booking cancelled successfully', 'success')
        
    except Exception as e:
        db.session.rollback()
        logging.error(f"Cancellation error: {str(e)}")
        flash('An error occurred during cancellation. Please try again.', 'danger')
    
    return redirect(url_for('profile'))

@app.route('/bookings/check_availability', methods=['POST'])
def check_seat_availability():
    showing_id = request.json.get('showing_id')
    seat_numbers = request.json.get('seat_numbers', [])
    
    if not showing_id or not seat_numbers:
        return jsonify({'error': 'Missing parameters'}), 400
    
    try:
        # Get the showing
        showing = db.session.get(Showing, showing_id)
        if not showing:
            return jsonify({'error': 'Showing not found'}), 404
            
        # Get all active bookings for this showing
        bookings = db.session.query(Booking).filter(
            Booking.showing_id == showing_id,
            Booking.status == 'active'
        ).all()
        
        # Collect all booked seats
        booked_seats = []
        for booking in bookings:
            if booking.seat_numbers:
                booked_seats.extend(booking.seat_numbers.split(','))
        
        # Check if any of the requested seats are already booked
        for seat in seat_numbers:
            if seat in booked_seats:
                return jsonify({
                    'available': False,
                    'message': 'Some seats are already taken'
                })
        
        # All seats are available
        return jsonify({
            'available': True,
            'message': 'Seats are available'
        })
        
    except Exception as e:
        logging.error(f"Availability check error: {str(e)}")
        return jsonify({'error': 'Error checking availability'}), 500

@app.route('/showing/<int:showing_id>/confirm', methods=['POST'])
def confirm_booking(showing_id):
    showing = db.session.get(Showing, showing_id)
    if not showing:
        flash('Showing not found', 'danger')
        return redirect(url_for('index'))

    # Example: Create a new booking (you can customize this logic)
    selected_seats = request.form.get('selected_seats')
    number_of_seats = int(request.form.get('number_of_seats', 1))
    total_price = showing.price * number_of_seats

    # Create a new booking
    booking = Booking(
        showing_id=showing_id,
        user_id=current_user.id,  # Assuming the user is logged in
        seats=selected_seats,  # Get selected seats from the form
        total_price=total_price
    )
    db.session.add(booking)
    db.session.commit()

    flash('Booking confirmed successfully!', 'success')
    return redirect(url_for('showing_detail', showing_id=showing_id))
