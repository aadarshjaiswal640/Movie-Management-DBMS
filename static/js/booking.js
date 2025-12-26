/**
 * Booking system functionality for MovieHub
 */

// Global variables
let selectedSeats = [];
let ticketPrice = 0;
let showingId = 0;
let theaterId = 0;

/**
 * Initialize the booking system
 * @param {number} _showingId - The showing ID
 * @param {number} _theaterId - The theater ID
 * @param {number} _price - The ticket price
 */
function initBooking(showing_id, theater_id, price) {
    showingId = showing_id;
    theaterId = theater_id;
    ticketPrice = price;
    
    // Load the seat map from the server
    loadSeatMap();
    
    // Add event listener for the booking form
    const bookingForm = document.getElementById('booking-form');
    if (bookingForm) {
        bookingForm.addEventListener('submit', function(event) {
            if (selectedSeats.length === 0) {
                event.preventDefault();
                alert('Please select at least one seat.');
                return false;
            }
        });
    }
}

/**
 * Load the seat map from the server
 */
function loadSeatMap() {
    fetch(`/theater/${theaterId}/seats?showing_id=${showingId}`)
        .then(response => {
            if (!response.ok) {
                throw new Error('Network response was not ok');
            }
            return response.json();
        })
        .then(data => {
            renderSeatMap(data);
        })
        .catch(error => {
            console.error('Error loading seat map:', error);
            const seatMap = document.getElementById('seat-map');
            seatMap.innerHTML = `
                <div class="alert alert-danger text-center">
                    <i class="fas fa-exclamation-circle"></i>
                    <p>Error loading seat map. Please try again later.</p>
                </div>
            `;
        });
}

/**
 * Render the seat map in the DOM
 * @param {Object} data - The seat map data from the server
 */
function renderSeatMap(data) {
    const seatMap = document.getElementById('seat-map');
    seatMap.innerHTML = '';
    
    // Create rows for each row in the seat map
    data.seat_map.forEach(row => {
        const rowElement = document.createElement('div');
        rowElement.className = 'seat-row';
        
        // Add row label
        const rowLabel = document.createElement('div');
        rowLabel.className = 'row-label';
        rowLabel.textContent = row[0].row;
        rowElement.appendChild(rowLabel);
        
        // Add seats for this row
        row.forEach(seat => {
            const seatElement = document.createElement('div');
            seatElement.className = `seat ${seat.status}`;
            seatElement.dataset.seatId = seat.id;
            seatElement.textContent = seat.number;
            
            // Add click event for seat selection (if available)
            if (seat.status === 'available') {
                seatElement.addEventListener('click', () => toggleSeatSelection(seat.id, seatElement));
            }
            
            rowElement.appendChild(seatElement);
        });
        
        seatMap.appendChild(rowElement);
    });
}

/**
 * Toggle seat selection when a seat is clicked
 * @param {string} seatId - The seat ID
 * @param {HTMLElement} seatElement - The seat DOM element
 */
function toggleSeatSelection(seatId, seatElement) {
    const index = selectedSeats.indexOf(seatId);
    
    if (index === -1) {
        // Seat not selected, add it
        selectedSeats.push(seatId);
        seatElement.classList.remove('available');
        seatElement.classList.add('selected');
    } else {
        // Seat already selected, remove it
        selectedSeats.splice(index, 1);
        seatElement.classList.remove('selected');
        seatElement.classList.add('available');
    }
    
    // Update the booking form
    updateBookingForm();
}

/**
 * Update the booking form with the selected seats
 */
function updateBookingForm() {
    const numSeatsInput = document.getElementById('num_seats');
    const seatNumbersInput = document.getElementById('seat_numbers');
    const selectedSeatsDisplay = document.getElementById('selected-seats-display');
    const totalPriceDisplay = document.getElementById('total-price');
    const submitButton = document.querySelector('#booking-form button[type="submit"]');
    
    // Update form fields
    numSeatsInput.value = selectedSeats.length;
    seatNumbersInput.value = selectedSeats.join(',');
    
    // Update display elements
    if (selectedSeats.length > 0) {
        selectedSeatsDisplay.textContent = selectedSeats.join(', ');
        const total = (selectedSeats.length * ticketPrice).toFixed(2);
        totalPriceDisplay.value = `$${total}`;
        submitButton.disabled = false;
    } else {
        selectedSeatsDisplay.textContent = 'None selected';
        totalPriceDisplay.value = '$0.00';
        submitButton.disabled = true;
    }
    
    // Check seat availability (to handle concurrent bookings)
    if (selectedSeats.length > 0) {
        checkSeatAvailability();
    }
}

/**
 * Check if selected seats are still available
 */
function checkSeatAvailability() {
    fetch('/bookings/check_availability', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            showing_id: showingId,
            seat_numbers: selectedSeats
        })
    })
    .then(response => response.json())
    .then(data => {
        const submitButton = document.querySelector('#booking-form button[type="submit"]');
        
        if (!data.available) {
            // Some seats are no longer available
            alert('Some of your selected seats have been taken. Please choose different seats.');
            loadSeatMap(); // Reload the seat map
            selectedSeats = [];
            updateBookingForm();
        }
    })
    .catch(error => {
        console.error('Error checking seat availability:', error);
    });
}

function getSelectedSeats() {
    return selectedSeats; // Use the global `selectedSeats` array
}

document.querySelector('.btn-success').addEventListener('click', function (event) {
    const selectedSeats = getSelectedSeats(); // Replace with your logic to get selected seats
    document.getElementById('selectedSeats').value = selectedSeats.join(',');
    document.getElementById('numberOfSeats').value = selectedSeats.length;

    if (selectedSeats.length === 0) {
        event.preventDefault(); // Prevent form submission if no seats are selected
        alert('Please select at least one seat.');
    }
});
