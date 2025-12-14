import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { AuthProvider } from './contexts/AuthContext';
import Navbar from './components/Navbar';
import PrivateRoute from './components/PrivateRoute'; // NEW: For protecting routes

// Import Pages
import LoginPage from './auth/pages/LoginPage';
import SignupPage from './auth/pages/SignupPage';
import ProjectsListPage from './projects/pages/ProjectsListPage';
import ProjectDetailPage from './projects/pages/ProjectDetailPage';

function App() {
    return (
        // Router must wrap everything
        <Router>
            {/* AuthProvider must wrap all components that need auth data */}
            <AuthProvider>
                <Navbar />
                <main className="container">
                    <Routes>
                        {/* Public Routes */}
                        <Route path="/login" element={<LoginPage />} />
                        <Route path="/signup" element={<SignupPage />} />

                        {/* Protected Routes: Only accessible when logged in */}
                        <Route element={<PrivateRoute />}>
                            <Route path="/" element={<ProjectsListPage />} exact />
                            <Route path="/projects/:id" element={<ProjectDetailPage />} />
                        </Route>
                    </Routes>
                </main>
            </AuthProvider>
        </Router>
    );
}

export default App;