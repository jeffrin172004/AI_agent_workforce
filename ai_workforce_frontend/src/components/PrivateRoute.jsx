import React from 'react';
import { Outlet, Navigate } from 'react-router-dom';
import { useAuth } from '../contexts/AuthContext';

const PrivateRoute = () => {
    const { user, loading } = useAuth();
    
    // While loading, don't show anything (e.g., checking tokens from storage)
    if (loading) {
        return <div>Loading...</div>; // Replace with a proper spinner later
    }

    // If user is logged in, render the child route content
    // Otherwise, redirect them to the login page
    return user ? <Outlet /> : <Navigate to="/login" />;
};

export default PrivateRoute;