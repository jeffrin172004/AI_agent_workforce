import React, { createContext, useState, useContext } from 'react';
import axios from 'axios';
import { useNavigate } from 'react-router-dom';
import { login, register } from '../api/auth';

const AuthContext = createContext(null);
export const useAuth = () => useContext(AuthContext);

// Helper to set Axios default header (Crucial for API security)
const setAuthHeader = (accessToken) => {
    if (accessToken) {
        axios.defaults.headers.common['Authorization'] = `Bearer ${accessToken}`;
    } else {
        delete axios.defaults.headers.common['Authorization'];
    }
};

// Helper to decode user data (simple version)
const getUserFromToken = (token) => {
    try {
        const payload = JSON.parse(atob(token.split('.')[1]));
        return {
            user_id: payload.user_id,
            username: payload.username || 'User',
        };
    } catch (e) {
        console.error("Failed to decode token:", e);
        return null;
    }
};

export const AuthProvider = ({ children }) => {
    const navigate = useNavigate();

    const [authTokens, setAuthTokens] = useState(() => {
        const tokens = localStorage.getItem('authTokens');
        if (tokens) {
            const data = JSON.parse(tokens);
            setAuthHeader(data.access); // Set header immediately on load
            return data;
        }
        return null;
    });
    const [user, setUser] = useState(() => 
        localStorage.getItem('user') ? JSON.parse(localStorage.getItem('user')) : null
    );
    const [loading, setLoading] = useState(false);
    const [authError, setAuthError] = useState(null);

    // --- Login Function ---
    const loginUser = async (username, password) => {
        setLoading(true);
        setAuthError(null);
        try {
            const data = await login(username, password);
            
            setAuthTokens(data);
            const userInfo = getUserFromToken(data.access);
            setUser(userInfo);

            localStorage.setItem('authTokens', JSON.stringify(data));
            localStorage.setItem('user', JSON.stringify(userInfo));
            setAuthHeader(data.access); // Set header after successful login

            navigate('/'); // Redirect to the Projects list page
        } catch (error) {
            const message = error.response?.data?.detail || 'Login failed. Check credentials.';
            setAuthError(message);
        } finally {
            setLoading(false);
        }
    };
    
    // --- Signup Function ---
    const registerUser = async (formData) => {
        setLoading(true);
        setAuthError(null);
        try {
            await register(formData.username, formData.email, formData.password, formData.password2);
            
            navigate('/login'); 
        } catch (error) {
            const errorData = error.response?.data || {};
            // Concatenate all validation errors from Django (e.g., username already taken)
            const message = Object.values(errorData).flat().join(' ') || 'Registration failed.';
            setAuthError(message);
        } finally {
            setLoading(false);
        }
    };

    // --- Logout Function ---
    const logoutUser = () => {
        setAuthTokens(null);
        setUser(null);
        localStorage.removeItem('authTokens');
        localStorage.removeItem('user');
        setAuthHeader(null); // Clear the header
        navigate('/login');
    };

    const contextData = {
        user,
        authTokens,
        loading,
        authError,
        loginUser,
        registerUser,
        logoutUser,
    };

    return (
        <AuthContext.Provider value={contextData}>
            {children}
        </AuthContext.Provider>
    );
};