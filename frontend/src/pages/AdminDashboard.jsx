import React, { useEffect, useState } from "react";
import axios from "axios";

const API_URL = "https://movie-reservation-system-backend-7b5g.onrender.com/api";

function AdminDashboard() {
  const [stats, setStats] = useState({});
  const [users, setUsers] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchAdminData();
  }, []);

  const fetchAdminData = async () => {
    const token = localStorage.getItem("token");

    try {
      const headers = {
        Authorization: `Token ${token}`
      };

      const [dashboardResponse, usersResponse, bookingsResponse] =
        await Promise.all([
          axios.get(`${API_URL}/admin/dashboard/`, { headers }),
          axios.get(`${API_URL}/admin/users/`, { headers }),
          axios.get(`${API_URL}/admin/bookings/`, { headers })
        ]);

      setStats(dashboardResponse.data);
      setUsers(usersResponse.data);
      setBookings(bookingsResponse.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load admin dashboard."
      );
    }
  };

  return (
    <div className="admin-dashboard">
      <div className="admin-header">
        <div>
          <h1>Admin Dashboard</h1>
          <p>Welcome back! Here's what's happening with your movie bookings.</p>
        </div>

        <span className="admin-badge">Administrator</span>
      </div>

      {error && <div className="admin-error">{error}</div>}

      <div className="admin-stats">
        <div className="stat-card users-card">
          <div className="stat-icon">👥</div>
          <div>
            <p>Total Users</p>
            <h2>{stats.total_users ?? 0}</h2>
          </div>
        </div>

        <div className="stat-card bookings-card">
          <div className="stat-icon">🎟️</div>
          <div>
            <p>Total Bookings</p>
            <h2>{stats.total_bookings ?? 0}</h2>
          </div>
        </div>

        <div className="stat-card confirmed-card">
          <div className="stat-icon">✅</div>
          <div>
            <p>Confirmed Bookings</p>
            <h2>{stats.confirmed_bookings ?? 0}</h2>
          </div>
        </div>

        <div className="stat-card revenue-card">
          <div className="stat-icon">💰</div>
          <div>
            <p>Total Revenue</p>
            <h2>₹{stats.total_revenue ?? 0}</h2>
          </div>
        </div>
      </div>

      <div className="admin-section">
        <div className="section-heading">
          <h2>Registered Users</h2>
          <span>{users.length} Users</span>
        </div>

        <div className="admin-table-wrapper">
          <table className="admin-table">
            <thead>
              <tr>
                <th>ID</th>
                <th>Username</th>
                <th>Email</th>
                <th>Joined Date</th>
              </tr>
            </thead>

            <tbody>
              {users.length > 0 ? (
                users.map((user) => (
                  <tr key={user.id}>
                    <td>#{user.id}</td>
                    <td className="admin-username">{user.username}</td>
                    <td>{user.email || "-"}</td>
                    <td>
                      {user.date_joined
                        ? new Date(user.date_joined).toLocaleDateString()
                        : "-"}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="4" className="admin-empty">
                    No registered users found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>

      <div className="admin-section">
        <div className="section-heading">
          <h2>Movie Bookings</h2>
          <span>{bookings.length} Bookings</span>
        </div>

        <div className="admin-table-wrapper">
          <table className="admin-table">
            <thead>
              <tr>
                <th>Booking ID</th>
                <th>Customer</th>
                <th>Movie</th>
                <th>Seats</th>
                <th>Status</th>
                <th>Amount</th>
              </tr>
            </thead>

            <tbody>
              {bookings.length > 0 ? (
                bookings.map((booking) => (
                  <tr key={booking.id}>
                    <td>#{booking.id}</td>
                    <td>{booking.user}</td>
                    <td>{booking.movie}</td>
                    <td>{booking.seats}</td>
                    <td>
                      <span className={`booking-status ${String(booking.status).toLowerCase()}`}>
                        {booking.status}
                      </span>
                    </td>
                    <td className="admin-amount">
                      ₹{booking.total_amount}
                    </td>
                  </tr>
                ))
              ) : (
                <tr>
                  <td colSpan="6" className="admin-empty">
                    No bookings found.
                  </td>
                </tr>
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}

export default AdminDashboard;