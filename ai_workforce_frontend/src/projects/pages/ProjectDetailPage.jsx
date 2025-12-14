import React, { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { fetchProjectDetails, fetchProjectArtifacts } from '../../api/projects';
import ArtifactRenderer from '../components/ArtifactRenderer'; // NEW: Import the renderer

const ProjectDetailPage = () => {
    const { id } = useParams(); // Get the project ID from the URL
    const [project, setProject] = useState(null);
    const [artifacts, setArtifacts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState(null);

    useEffect(() => {
        loadProjectData(id);
    }, [id]);

    const loadProjectData = async (projectId) => {
        setLoading(true);
        try {
            const projectData = await fetchProjectDetails(projectId);
            setProject(projectData);

            // Fetch artifacts (the generated output)
            const artifactData = await fetchProjectArtifacts(projectId);
            setArtifacts(artifactData);

            setError(null);
        } catch (err) {
            setError("Failed to load project data. You may not own this project or the backend failed.");
            console.error(err.response || err);
        } finally {
            setLoading(false);
        }
    };

    if (loading) return <div className="loading">Loading project details...</div>;
    if (error) return <div className="error-message">Error: {error}</div>;
    if (!project) return <div className="error-message">Project not found.</div>;

    return (
        <div className="project-detail-page">
            <h1>Project: {project.name}</h1>
            <p className="project-description">**Instruction:** {project.description}</p>
            <hr />

            <h2>Generated Artifacts ({artifacts.length})</h2>
            
            {artifacts.length === 0 ? (
                <p>No artifacts found yet. The Manager Agent is likely still working on the instructions.</p>
            ) : (
                <div className="artifacts-list">
                    {artifacts.map((artifact) => (
                        <div key={artifact.id} className={`artifact-card artifact-type-${artifact.type}`}>
                            <h3>{artifact.type.toUpperCase()}: {artifact.path || 'Report'}</h3>
                            
                            {/* MODIFIED: Using the reusable ArtifactRenderer component */}
                            <ArtifactRenderer content={artifact.content} />
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
};

export default ProjectDetailPage;