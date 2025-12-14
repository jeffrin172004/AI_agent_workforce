import React from 'react';
import SignupForm from '../components/SignupForm';

const SignupPage = () => {
    return (
        <div className="auth-page">
            <SignupForm />
            <p>
                Already have an account? <a href="/login">Log In</a>
            </p>
        </div>
    );
};

export default SignupPage;