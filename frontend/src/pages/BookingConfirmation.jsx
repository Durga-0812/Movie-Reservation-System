import { useLocation, useNavigate } from "react-router-dom";
import { useState } from "react";
import axios from "axios";

const API_URL = "https://movie-reservation-system-backend-7b5g.onrender.com/api";

function BookingConfirmation() {
  const location = useLocation();
  const navigate = useNavigate();

  const {
    movieId,
    movieName,
    selectedSeats,
    showId,
    show,
    finalAmount
  } = location.state || {};

  const [booking, setBooking] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const [idempotencyKey] = useState(() => crypto.randomUUID());

  const confirmBooking = async () => {
    const token = localStorage.getItem("token");
    const USER_ID = Number(localStorage.getItem("user_id"));

    if (!token || !USER_ID) {
      alert("Please login before booking a movie.");
      navigate("/login");
      return;
    }

    if (!movieId || !showId) {
      setError("Movie or show information is missing. Please select the show again.");
      return;
    }

    if (!selectedSeats || selectedSeats.length === 0) {
      setError("No seats selected.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const response = await axios.post(
        `${API_URL}/bookings/`,
        {
          movie_id: Number(movieId),
          show_id: Number(showId),
          user_id: USER_ID,
          seat_numbers: selectedSeats,
          idempotency_key: idempotencyKey
        },
        {
          headers: {
            Authorization: `Token ${token}`
          }
        }
      );

      setBooking(response.data);

    } catch (err) {
      console.error("Booking error:", err.response?.data || err);

      setError(
        err.response?.data?.error ||
        "Booking failed. Please try again."
      );

    } finally {
      setLoading(false);
    }
  };

  const printTicket = () => {
    window.print();
  };

  if (!movieId || !selectedSeats || !showId) {
    return (
      <div className="container">
        Invalid booking request. Please select your movie, theatre and seats again.
        <br />
        <button onClick={() => navigate("/")}>
          Back to Home
        </button>
      </div>
    );
  }

  const showDate = booking?.show_time
    ? new Date(booking.show_time).toLocaleString()
    : show?.start_time
    ? new Date(show.start_time).toLocaleString()
    : "Not scheduled";

  const theatreLocation = [
    booking?.theatre_address || show?.theatre_details?.address,
    booking?.theatre_city || show?.theatre_details?.city
  ].filter(Boolean).join(", ");

  const totalAmount = booking?.total_amount ?? finalAmount;

  return (
    <div className="confirmation-container">

      {!booking ? (
        <>
          <h1>Confirm Your Booking</h1>

          <div className="confirmation-card">

            <h2>{movieName}</h2>

            <p>
              Theatre: {show?.theatre_details?.name || "Selected Theatre"}
            </p>

            <p>
              Screen: {show?.screen_details?.screen_number || "Selected Screen"}
            </p>

            <p>
              Selected Seats: {selectedSeats.join(", ")}
            </p>

            <p>
              Number of Seats: {selectedSeats.length}
            </p>

            <p>
              Total Amount: ₹{Number(finalAmount || 0).toFixed(2)}
            </p>

            <button
              onClick={confirmBooking}
              disabled={loading}
            >
              {loading ? "Processing..." : "Confirm Booking"}
            </button>

            {error && (
              <p className="error">
                {error}
              </p>
            )}

          </div>
        </>
      ) : (

        <div className="ticket-page">

          <div className="ticket-card">

            <div className="ticket-header">
              <h1>🎬 MOVIE TICKET</h1>
              <p>YOUR BOOKING IS CONFIRMED</p>
            </div>

            <div className="ticket-movie">
              <h2>{booking.movie_name || movieName}</h2>

              <span className="ticket-status">
                {booking.status}
              </span>
            </div>

            <div className="ticket-divider"></div>

            <div className="ticket-details">

              <div className="ticket-detail">
                <span>BOOKING ID</span>
                <strong>#{booking.id}</strong>
              </div>

              <div className="ticket-detail">
                <span>CUSTOMER</span>
                <strong>
                  {booking.username ||
                    localStorage.getItem("username") ||
                    "Customer"}
                </strong>
              </div>

              <div className="ticket-detail">
                <span>THEATRE</span>
                <strong>
                  {booking.theatre_name ||
                    show?.theatre_details?.name ||
                    "Not available"}
                </strong>
              </div>

              <div className="ticket-detail">
                <span>LOCATION</span>
                <strong>
                  {theatreLocation || "Not available"}
                </strong>
              </div>

              <div className="ticket-detail">
                <span>SCREEN</span>
                <strong>
                  {booking.screen_number ||
                    show?.screen_details?.screen_number ||
                    "Not assigned"}
                </strong>
              </div>

              <div className="ticket-detail">
                <span>SHOW DATE & TIME</span>
                <strong>{showDate}</strong>
              </div>

              <div className="ticket-detail">
                <span>SEATS</span>
                <strong>
                  {booking.booking_seats?.length
                    ? booking.booking_seats
                        .map((seat) => seat.seat_number)
                        .join(", ")
                    : selectedSeats.join(", ")}
                </strong>
              </div>

              <div className="ticket-detail">
                <span>NUMBER OF TICKETS</span>
                <strong>
                  {booking.booking_seats?.length || selectedSeats.length}
                </strong>
              </div>

            </div>

            <div className="ticket-divider"></div>

            <div className="ticket-total">
              <span>TOTAL AMOUNT</span>
              <strong>
                INR {booking.total_amount}
              </strong>
            </div>

            <div className="ticket-footer">
              <p>Thank you for booking with us!</p>
              <p>Please show this ticket at the theatre entrance.</p>
            </div>

          </div>

          <div className="ticket-actions">

            <button onClick={printTicket}>
              🖨️ Print Ticket
            </button>

            <button onClick={() => navigate("/history")}>
              My Bookings
            </button>

            <button onClick={() => navigate("/")}>
              Back to Home
            </button>

          </div>

        </div>
      )}

    </div>
  );
}

export default BookingConfirmation;