import { Link, useNavigate, useLocation } from "react-router-dom";
import { useState, useEffect } from "react";

function Navbar() {
  const navigate = useNavigate();
  const location = useLocation();

  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [username, setUsername] = useState("");

  useEffect(() => {
    const token = localStorage.getItem("token");

    setIsLoggedIn(!!token);
    setUsername(localStorage.getItem("username") || "");
  }, [location.pathname]);

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("username");
    localStorage.removeItem("user_id");

    setIsLoggedIn(false);
    setUsername("");

    navigate("/");
  };

  return (
    <nav className="navbar">
      <Link to="/" className="logo">
        🎬 MovieBook
      </Link>

      <div className="nav-links">
        <Link to="/">Home</Link>

        {isLoggedIn ? (
          <>
            <Link to="/history">My Bookings</Link>
            <span className="welcome-text">Welcome, {username}</span>
            <button className="logout-btn" onClick={handleLogout}>
              Logout
            </button>
          </>
        ) : (
          <>
            <Link to="/login">Login</Link>
            <Link to="/register">Register</Link>
          </>
        )}
      </div>
    </nav>
  );
}

export default Navbar;