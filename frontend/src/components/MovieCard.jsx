import { useNavigate } from "react-router-dom";

function MovieCard({ movie }) {
  const navigate = useNavigate();

  return (
    <div className="movie-card">

      <div className="movie-poster">
        {movie.poster ? (
          <img
            src={movie.poster}
            alt={movie.name}
            className="movie-poster-image"
          />
        ) : (
          <div className="poster-placeholder">
            🎬
          </div>
        )}
      </div>

      <div className="movie-details">

        <h2>{movie.name}</h2>

        <p>{movie.description}</p>

        <p>Language: {movie.language}</p>

        <p>Duration: {movie.duration} minutes</p>

        <p>
          <strong>Ticket Price:</strong> ₹{movie.ticket_price}
        </p>

        <button onClick={() => navigate(`/shows/${movie.id}`)}>
          Book Tickets
        </button>

      </div>

    </div>
  );
}

export default MovieCard;
