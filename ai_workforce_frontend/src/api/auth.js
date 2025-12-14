import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8000/api/';

/**
 * Registers a new user (Signup)
 */
export const register = async (username, email, password, password2) => {
    // Note: We use the /api/register/ endpoint
    const response = await axios.post(`${API_BASE_URL}register/`, {
        username,
        email,
        password,
        password2,
    });
    return response.data;
};

/**
 * Logs in a user and retrieves JWT tokens
 */
export const login = async (username, password) => {
    // Note: We use the /api/token/ endpoint
    const response = await axios.post(`${API_BASE_URL}token/`, {
        username,
        password,
    });
    return response.data;
};

/**
 * Common function to set the Authorization header for all secured requests
 */
export const getAuthHeader = (accessToken) => {
    return {
        headers: {
            Authorization: `Bearer ${accessToken}`,
            'Content-Type': 'application/json',
        }
    };
};