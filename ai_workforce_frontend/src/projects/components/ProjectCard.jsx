import React from 'react';
import { Link } from 'react-router-dom';

/**
 * Renders a clickable card for a single Project object.
 */
const ProjectCard = ({ project }) => {
    return (
        <div className="project-card">
            <h4>{project.name}</h4>
            <p className="project-description-short">
                {project.description.substring(0, 100)}...
            </p>
            <p className="status-badge">
                Status: {project.status || 'In Progress'} {/* Uses dummy status for now */}
            </p>
            <Link to={`/projects/${project.id}`} className="button-link">
                View Details
            </Link>
        </div>
    );
};

export default ProjectCard;