import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import axios from "axios";
import "./ShowSelection.css";

const API_URL = "https://movie-reservation-system-backend-7b5g.onrender.com/api";

function ShowSelection() {
  const { movieId } = useParams();
  const navigate = useNavigate();

  const [shows, setShows] = useState([]);
  const [movieName, setMovieName] = useState("");
  const [poster, setPoster] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    axios
      .get(`${API_URL}/movies/${movieId}/shows/`)
      .then((response) => {
        setShows(response.data.shows || []);
        setMovieName(response.data.movie || "");
        setPoster(response.data.poster || "");
        setLoading(false);
      })
      .catch((error) => {
        console.error("Error fetching shows:", error);
        setError("Unable to load shows. Please try again.");
        setLoading(false);
      });
  }, [movieId]);

  if (loading) {
    return <div className="show-loading">Loading available shows...</div>;
  }

  if (error) {
    return <div className="show-error">{error}</div>;
  }

  return (
    <div className="show-page">

      <div className="show-page-header">

        <h1>{movieName}</h1>

        {poster && (
          <div className="show-poster-container">
            <img
              src={poster}
              alt={movieName}
              className="show-movie-poster"
            />
          </div>
        )}

        <p>Select your preferred theatre and showtime</p>

      </div>

      <div className="show-section">

        <h2>Available Theatres</h2>

        {shows.length === 0 ? (
          <div className="no-shows">
            <h3>No Shows Available</h3>
            <p>There are currently no upcoming shows for this movie.</p>
          </div>
        ) : (
          shows.map((show) => (
            <div className="theatre-card" key={show.id}>

              <div className="theatre-card-header">
                <div>
                  <h3>🏢 {show.theatre_details?.name}</h3>
                  <p className="theatre-location">
                    📍 {show.theatre_details?.address},{" "}
                    {show.theatre_details?.city}
                  </p>
                </div>

                <span className="theatre-badge">Available</span>
              </div>

              <div className="theatre-divider"></div>

              <div className="show-details">

                <div className="show-info">
                  <span className="info-label">Screen</span>
                  <strong>
                    {show.screen_details?.screen_number}
                  </strong>
                </div>

                <div className="show-info">
                  <span className="info-label">Ticket Price</span>
                  <strong className="ticket-price">
                    ₹{show.ticket_price}
                  </strong>
                </div>

                <div className="show-info">
                  <span className="info-label">Show Date & Time</span>
                  <strong>
                    {new Date(show.start_time).toLocaleString()}
                  </strong>
                </div>

              </div>

              <button
                className="select-show-button"
                onClick={() =>
                  navigate(`/seats/${movieId}`, {
                    state: {
                      show: show,
                    },
                  })
                }
              >
                Select Seats →
              </button>

            </div>
          ))
        )}

      </div>
    </div>
  );
}

export default ShowSelection;
