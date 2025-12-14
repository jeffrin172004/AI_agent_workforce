import React, { useState, useEffect } from 'react';
import { useAuth } from '../../contexts/AuthContext';
import { fetchProjects, createProject, instructProject } from '../../api/projects';
import ProjectCard from '../components/ProjectCard'; // NEW: Import the card component

const ProjectsListPage = () => {
    const { user } = useAuth();
    const [projects, setProjects] = useState([]);
    const [loading, setLoading] = useState(true);
    const [newProject, setNewProject] = useState({ name: '', description: '' });
    const [error, setError] = useState(null);

    useEffect(() => {
        loadProjects();
    }, []);

    const loadProjects = async () => {
        setLoading(true);
        try {
            const data = await fetchProjects();
            setProjects(data);
            setError(null);
        } catch (err) {
            // The user may have fixed the auth issue, but error remains in state. Check the console.
            console.error("Failed to load projects:", err);
            setError("Failed to load projects. Ensure your backend is running.");
        } finally {
            setLoading(false);
        }
    };

    const handleCreateSubmit = async (e) => {
        e.preventDefault();
        setError(null);
        if (!newProject.name || !newProject.description) {
            setError("Name and Description are required.");
            return;
        }

        try {
            // 1. Create the project
            const newProjectData = await createProject(newProject.name, newProject.description);
            
            // 2. Automatically instruct the new project (CEO instruction)
            const instruction = `Please create a complete project blueprint and initial files based on this description: ${newProject.description}`;
            await instructProject(newProjectData.id, instruction);
            
            // 3. Refresh the list and reset the form
            setNewProject({ name: '', description: '' });
            loadProjects(); 
            alert(`Project "${newProjectData.name}" created and instruction sent to Manager Agent!`);

        } catch (err) {
            setError("Failed to create project or send instruction.");
            console.error(err.response || err);
        }
    };

    if (loading) return <div className="loading">Loading projects...</div>;

    return (
        <div className="projects-list-page">
            <h2>Welcome to your Dashboard, {user?.username}</h2>
            
            <div className="project-creation-form form-container">
                <h3>Start a New Project</h3>
                {error && <p className="error-message">{error}</p>}
                <form onSubmit={handleCreateSubmit}>
                    <input
                        type="text"
                        placeholder="Project Name"
                        value={newProject.name}
                        onChange={(e) => setNewProject({ ...newProject, name: e.target.value })}
                        required
                    />
                    <textarea
                        placeholder="Detailed Project Description / Instruction"
                        rows="4"
                        value={newProject.description}
                        onChange={(e) => setNewProject({ ...newProject, description: e.target.value })}
                        required
                    ></textarea>
                    <button type="submit">Create Project & Instruct Manager</button>
                </form>
            </div>

            <h3>Your Projects</h3>
            {projects.length === 0 ? (
                <p>You have no projects yet. Use the form above to start one.</p>
            ) : (
                <div className="project-cards-container">
                    {/* MODIFIED: Using the reusable ProjectCard component */}
                    {projects.map((project) => (
                        <ProjectCard key={project.id} project={project} />
                    ))}
                </div>
            )}
        </div>
    );
};

export default ProjectsListPage;