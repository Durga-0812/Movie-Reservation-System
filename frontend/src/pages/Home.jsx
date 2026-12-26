import { useEffect, useState } from "react";
import axios from "axios";
import MovieCard from "../components/MovieCard";

const API_URL = "https://movie-reservation-system-backend-7b5g.onrender.com/api";

function Home() {
  const [movies, setMovies] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    axios.get(`${API_URL}/movies/`)
      .then(response => {
        console.log("API Response:", response.data);
        setMovies(response.data);
        setLoading(false);
      })
      .catch(error => {
        console.error("Error fetching movies:", error);
        setLoading(false);
      });
  }, []);

  return (
    <div className="container">
      <h1>Now Showing</h1>

      {loading && <p>Loading movies...</p>}

      {!loading && movies.length === 0 && (
        <p>No movies available.</p>
      )}

      <div className="movie-list">
        {movies.map(movie => (
          <MovieCard key={movie.id} movie={movie} />
        ))}
      </div>
    </div>
  );
}

export default Home;