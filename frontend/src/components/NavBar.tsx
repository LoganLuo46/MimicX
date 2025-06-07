import { NavLink, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import './NavBar.css';

const NavBar = () => {
  const navigate = useNavigate();
  const { logout } = useAuth();
  const handleLogout = () => {
    // Add logout logic here
    logout();
    navigate('/login');
  };

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <div className="nav-links">
          <NavLink to="/home" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            Home
          </NavLink>
          <NavLink to="/profile/me" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            My Profile
          </NavLink>
          <NavLink to="/search-users" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            Search
          </NavLink>
          <NavLink to="/following" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            Following
          </NavLink>
          <NavLink to="/blocked-users" className={({ isActive }) => `nav-link ${isActive ? 'active' : ''}`}>
            Blocked
          </NavLink>
          <button onClick={handleLogout} className="nav-link logout-btn">
            Logout
          </button>
        </div>
      </div>
    </nav>
  );
};

export default NavBar; 