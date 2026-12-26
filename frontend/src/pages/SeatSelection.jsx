import { useEffect, useState } from "react";
import { useParams, useNavigate, useLocation } from "react-router-dom";
import axios from "axios";
import "./SeatSelection.css";

const API_URL = "https://movie-reservation-system-backend-7b5g.onrender.com/api";

function SeatSelection() {
  const { movieId } = useParams();
  const navigate = useNavigate();
  const location = useLocation();

  const show = location.state?.show;

  const [seats, setSeats] = useState([]);
  const [movieName, setMovieName] = useState("");
  const [selectedSeats, setSelectedSeats] = useState([]);
  const [price, setPrice] = useState(150);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!show?.id) {
      navigate(`/shows/${movieId}`);
      return;
    }

    axios
      .get(`${API_URL}/shows/${show.id}/seats/`)
      .then((response) => {
        setSeats(response.data.available_seats || []);
        setMovieName(response.data.movie);
        setPrice(Number(response.data.ticket_price));
        setLoading(false);
      })
      .catch((error) => {
        console.error("Error loading seats:", error);
        setLoading(false);
      });
  }, [movieId, show, navigate]);

  const toggleSeat = (seatNumber) => {
    setSelectedSeats((previous) => {
      if (previous.includes(seatNumber)) {
        return previous.filter((seat) => seat !== seatNumber);
      }

      if (previous.length >= 6) {
        alert("Maximum 6 seats can be selected");
        return previous;
      }

      return [...previous, seatNumber];
    });
  };

  const totalPrice = selectedSeats.length * price;
  const discount = selectedSeats.length >= 4 ? totalPrice * 0.15 : 0;
  const finalAmount = totalPrice - discount;

  const rows = ["A", "B", "C", "D"];

  if (loading) {
    return <h2>Loading seats...</h2>;
  }

  return (
    <div className="seat-page">

      <div className="seat-header">
        <h1>{movieName}</h1>
        <p>{show.theatre_details?.name} | {show.screen_details?.screen_number}</p>
        <p>{new Date(show.start_time).toLocaleString()}</p>
      </div>

      <div className="cinema-screen">
        <div className="screen-shape"></div>
        <p>SCREEN THIS WAY</p>
      </div>

      <div className="seat-layout">

        {rows.map((row) => (
          <div className="seat-row" key={row}>

            <span className="row-label">{row}</span>

            {Array.from({ length: 5 }, (_, index) => {
              const seatNumber = `${row}${index + 1}`;

              const seat = seats.find(
                (item) => item.seat_number === seatNumber
              );

              const isBooked = !seat || seat.status === "BOOKED";
              const isSelected = selectedSeats.includes(seatNumber);

              return (
                <button
                  key={seatNumber}
                  className={`seat ${
                    isBooked
                      ? "booked"
                      : isSelected
                      ? "selected"
                      : "available"
                  }`}
                  disabled={isBooked}
                  onClick={() => toggleSeat(seatNumber)}
                >
                  {seatNumber}
                </button>
              );
            })}

          </div>
        ))}

      </div>

      <div className="seat-legend">
        <span><i className="legend-box available"></i> Available</span>
        <span><i className="legend-box selected"></i> Selected</span>
        <span><i className="legend-box booked"></i> Booked</span>
      </div>

      <div className="booking-summary">

        <h2>Booking Summary</h2>

        <p>Selected Seats: {selectedSeats.join(", ") || "None"}</p>
        <p>Ticket Price: ₹{price}</p>
        <p>Total: ₹{totalPrice.toFixed(2)}</p>
        <p>Discount: ₹{discount.toFixed(2)}</p>

        <h2 className="final-amount">
          Final Amount: ₹{finalAmount.toFixed(2)}
        </h2>

        <button
          className="continue-button"
          disabled={selectedSeats.length === 0}
          onClick={() =>
            navigate("/confirmation", {
              state: {
                movieId,
                movieName,
                showId: show.id,
                show,
                selectedSeats,
                finalAmount,
              },
            })
          }
        >
          Continue to Booking
        </button>

      </div>
    </div>
  );
}

export default SeatSelection;