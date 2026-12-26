import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";

const API_URL = "http://127.0.0.1:8000/api";

function BookingHistory() {
  const navigate = useNavigate();

  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);

  const fetchBookings = async () => {
    const token = localStorage.getItem("token");
    const USER_ID = Number(localStorage.getItem("user_id"));

    if (!token || !USER_ID) {
      alert("Please login to view your booking history.");
      navigate("/login");
      return;
    }

    try {
      const response = await axios.get(
        `${API_URL}/users/${USER_ID}/bookings/`,
        {
          headers: {
            Authorization: `Token ${token}`
          }
        }
      );

      setBookings(response.data);

    } catch (error) {
      console.error("Error fetching bookings:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBookings();
  }, []);

  const cancelBooking = async (bookingId) => {
    const token = localStorage.getItem("token");

    const confirmCancel = window.confirm(
      "Are you sure you want to cancel this booking?"
    );

    if (!confirmCancel) return;

    try {
      await axios.post(
        `${API_URL}/bookings/${bookingId}/cancel/`,
        {},
        {
          headers: {
            Authorization: `Token ${token}`
          }
        }
      );

      alert("Booking cancelled successfully!");

      fetchBookings();

    } catch (error) {
      alert(
        error.response?.data?.error || "Cancellation failed"
      );
    }
  };

  if (loading) {
    return <h2 className="history-heading">Loading bookings...</h2>;
  }

  return (
    <div className="history-container">

      <h1>My Booking History</h1>

      {bookings.length === 0 ? (
        <p>No bookings found.</p>
      ) : (

        <div className="history-list">

          {bookings.map(booking => (

            <div className="history-card" key={booking.id}>

              <h2>{booking.movie_name}</h2>

              <p>
                <strong>Booking ID:</strong> {booking.id}
              </p>

              <p>
                <strong>Seats:</strong>{" "}
                {booking.booking_seats.map(
                  seat => seat.seat_number
                ).join(", ")}
              </p>

              <p>
                <strong>Booking Date:</strong>{" "}
                {new Date(booking.booking_date).toLocaleString()}
              </p>

              <p>
                <strong>Total Amount:</strong>{" "}
                ₹{booking.total_amount}
              </p>

              <p>
                <strong>Status:</strong>{" "}
                <span className={
                  booking.status === "CONFIRMED"
                    ? "status-confirmed"
                    : "status-cancelled"
                }>
                  {booking.status}
                </span>
              </p>

              {booking.status === "CONFIRMED" && (

                <button
                  className="cancel-button"
                  onClick={() => cancelBooking(booking.id)}
                >
                  Cancel Booking
                </button>

              )}

            </div>

          ))}

        </div>
      )}

    </div>
  );
}

export default BookingHistory;