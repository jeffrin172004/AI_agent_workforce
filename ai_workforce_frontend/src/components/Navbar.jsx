import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const Navbar = () => {
    const { user, logoutUser } = useAuth();

    return (
        <header className="navbar">
            <Link to="/" className="nav-logo">
                AI Workforce Platform
            </Link>
            <nav className="nav-links">
                {user ? (
                    <>
                        <span className="nav-welcome">
                            Hello, {user.username}
                        </span>
                        <button onClick={logoutUser} className="nav-button">
                            Logout
                        </button>
                    </>
                ) : (
                    <>
                        <Link to="/login" className="nav-link">
                            Login
                        </Link>
                        <Link to="/signup" className="nav-link">
                            Sign Up
                        </Link>
                    </>
                )}
            </nav>
        </header>
    );
};

export default Navbar;