import { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { User, Mail, Lock, UserPlus } from 'lucide-react';
import useAuth from '../../hooks/useAuth';
import { apiErrorMessage } from '../../services/api';

export default function Register() {
  const navigate = useNavigate();
  const { register, isAuthenticated, isLoading } = useAuth();

  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    confirmPassword: '',
  });
  const [error, setError] = useState('');

  if (isAuthenticated) {
    navigate('/dashboard', { replace: true });
    return null;
  }

  const handleChange = (e) => {
    setForm({ ...form, [e.target.name]: e.target.value });
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    const full_name = form.full_name.trim();
    const email = form.email.trim().toLowerCase();

    if (full_name.length < 2 || full_name.length > 150) {
      setError('Full name must contain 2 to 150 characters.');
      return;
    }

    if (form.password.length < 8 || form.password.length > 128) {
      setError('Password must contain 8 to 128 characters.');
      return;
    }

    if (form.password !== form.confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    try {
      await register({
        full_name,
        email,
        password: form.password,
      });

      navigate('/login', {
        replace: true,
        state: {
          registrationSuccess: 'Account created successfully. Please sign in.',
        },
      });
    } catch (err) {
      setError(apiErrorMessage(err));
    }
  };

  return (
    <main className="auth-page">
      <section className="auth-visual">
        <Link to="/" className="auth-brand">
          <span className="auth-brand-icon"><UserPlus /></span>
          Intelligent<span className="auth-brand-accent">Finance</span>
        </Link>

        <div className="auth-visual-content">
          <span className="auth-eyebrow">START YOUR JOURNEY</span>
          <h1>Build a smarter financial future.</h1>
          <p>Manage your money, understand your spending, and reach your financial goals with AI-powered assistance.</p>
        </div>

        <div className="auth-visual-footer">
          Intelligent Finance Advisor
        </div>
      </section>

      <section className="auth-form-section">
        <div className="auth-form-container">
          <div className="auth-heading">
            <span className="auth-eyebrow">GET STARTED</span>
            <h2>Create your account</h2>
            <p>Enter your details to get started.</p>
          </div>

          {error && <div className="auth-error" role="alert">{error}</div>}

          <form className="auth-form" onSubmit={handleSubmit}>
            <label htmlFor="full_name">Full name</label>
            <div className="auth-input-wrap">
              <User size={19} />
              <input
                id="full_name"
                name="full_name"
                placeholder="Your full name"
                autoComplete="name"
                minLength={2}
                maxLength={150}
                value={form.full_name}
                onChange={handleChange}
                required
              />
            </div>

            <label htmlFor="register-email">Email address</label>
            <div className="auth-input-wrap">
              <Mail size={19} />
              <input
                id="register-email"
                name="email"
                type="email"
                placeholder="you@example.com"
                autoComplete="email"
                value={form.email}
                onChange={handleChange}
                required
              />
            </div>

            <label htmlFor="register-password">Password</label>
            <div className="auth-input-wrap">
              <Lock size={19} />
              <input
                id="register-password"
                name="password"
                type="password"
                placeholder="At least 8 characters"
                minLength={8}
                maxLength={128}
                autoComplete="new-password"
                value={form.password}
                onChange={handleChange}
                required
              />
            </div>

            <label htmlFor="confirm-password">Confirm password</label>
            <div className="auth-input-wrap">
              <Lock size={19} />
              <input
                id="confirm-password"
                name="confirmPassword"
                type="password"
                placeholder="Repeat your password"
                autoComplete="new-password"
                value={form.confirmPassword}
                onChange={handleChange}
                required
              />
            </div>

            <button className="auth-submit" type="submit" disabled={isLoading}>
              {isLoading ? 'Creating account...' : 'Create account'}
            </button>
          </form>

          <p className="auth-switch">
            Already have an account? <Link to="/login">Sign in</Link>
          </p>
        </div>
      </section>
    </main>
  );
}
