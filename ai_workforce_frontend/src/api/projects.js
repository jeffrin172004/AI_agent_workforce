import axios from 'axios';
import { getAuthHeader } from './auth'; // Assuming getAuthHeader is available here

const API_BASE_URL = 'http://127.0.0.1:8000/api/';

/**
 * Fetches all projects owned by the currently logged-in user.
 * GET /api/projects/
 */
export const fetchProjects = async (accessToken) => {
    // Axios is configured with the JWT Bearer header globally in AuthContext, 
    // but explicit header passing here serves as a fallback/reminder of security
    const response = await axios.get(`${API_BASE_URL}projects/`);
    return response.data;
};

/**
 * Fetches the details and related data for a single project.
 * GET /api/projects/{id}
 */
export const fetchProjectDetails = async (projectId, accessToken) => {
    const response = await axios.get(`${API_BASE_URL}projects/${projectId}/`);
    return response.data;
};

/**
 * Fetches the generated artifacts (code, docs) for a single project.
 * GET /api/projects/{id}/artifacts/
 */
export const fetchProjectArtifacts = async (projectId, accessToken) => {
    const response = await axios.get(`${API_BASE_URL}projects/${projectId}/artifacts/`);
    return response.data;
};

/**
 * Submits the instruction to the Manager Agent.
 * POST /api/projects/{id}/instruct/
 */
export const instructProject = async (projectId, instruction, accessToken) => {
    const response = await axios.post(
        `${API_BASE_URL}projects/${projectId}/instruct/`,
        { instruction: instruction }
    );
    return response.data; // Expects a status message (202 Accepted)
};

/**
 * Creates a new project.
 * POST /api/projects/
 */
export const createProject = async (name, description, accessToken) => {
    const response = await axios.post(`${API_BASE_URL}projects/`, {
        name,
        description,
    });
    return response.data;
};