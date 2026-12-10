import { useState } from 'react';
import { Link, Navigate, useNavigate } from 'react-router-dom';
import {
  ArrowRight, Eye, EyeOff, LockKeyhole, Mail,
  ShieldCheck, Sparkles, Wallet,
} from 'lucide-react';

import useAuth from '../../hooks/useAuth';
import { apiErrorMessage } from '../../services/api';

export default function Login() {
  const navigate = useNavigate();
  const { login, isAuthenticated, isLoading } = useAuth();

  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [error, setError] = useState('');

  if (isAuthenticated) {
    return <Navigate to="/dashboard" replace />;
  }

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim())) {
      setError('Please enter a valid email address.');
      return;
    }

    if (!password) {
      setError('Please enter your password.');
      return;
    }

    try {
      await login(email, password);
      navigate('/dashboard', { replace: true });
    } catch (err) {
      setError(apiErrorMessage(err));
    }
  };

  return (
    <main className="auth-page">
      <section className="auth-visual">
        <Link to="/" className="auth-brand">
          <span className="auth-brand-icon"><Wallet size={23} /></span>
          <span>Intelligent<span className="auth-brand-accent">Finance</span></span>
        </Link>

        <div className="auth-visual-content">
          <div className="auth-orbit">
            <div className="auth-orbit-ring auth-orbit-ring-one" />
            <div className="auth-orbit-ring auth-orbit-ring-two" />
            <div className="auth-orbit-core"><Sparkles size={54} /></div>
            <div className="auth-orbit-node auth-node-one"><Wallet size={21} /></div>
            <div className="auth-orbit-node auth-node-two"><ShieldCheck size={21} /></div>
          </div>

          <span className="auth-eyebrow">SMARTER FINANCIAL DECISIONS</span>
          <h1>Your money deserves a smarter future.</h1>
          <p>
            Understand your finances, optimize your budget, and make
            confident decisions with your intelligent financial assistant.
          </p>

          <div className="auth-feature-list">
            <div><ShieldCheck size={18} /> Secure personal finance management</div>
            <div><Sparkles size={18} /> AI-powered financial insights</div>
            <div><Wallet size={18} /> One place for your financial goals</div>
          </div>
        </div>

        <div className="auth-visual-footer">
          Intelligent Finance Advisor · Your financial clarity starts here.
        </div>
      </section>

      <section className="auth-form-section">
        <div className="auth-form-container">
          <div className="auth-mobile-brand">
            <span className="auth-brand-icon"><Wallet size={22} /></span>
            Intelligent Finance
          </div>

          <div className="auth-heading">
            <span className="auth-eyebrow">WELCOME BACK</span>
            <h2>Sign in to your account</h2>
            <p>Enter your credentials to access your financial dashboard.</p>
          </div>

          {error && <div className="auth-error" role="alert">{error}</div>}

          <form className="auth-form" onSubmit={handleSubmit}>
            <label htmlFor="login-email">Email address</label>
            <div className="auth-input-wrap">
              <Mail size={19} />
              <input
                id="login-email"
                type="email"
                placeholder="you@example.com"
                autoComplete="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                required
              />
            </div>

            <label htmlFor="login-password">Password</label>
            <div className="auth-input-wrap">
              <LockKeyhole size={19} />
              <input
                id="login-password"
                type={showPassword ? 'text' : 'password'}
                placeholder="Enter your password"
                autoComplete="current-password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                required
              />
              <button
                className="auth-password-toggle"
                type="button"
                onClick={() => setShowPassword((value) => !value)}
                aria-label={showPassword ? 'Hide password' : 'Show password'}
              >
                {showPassword ? <EyeOff size={19} /> : <Eye size={19} />}
              </button>
            </div>

            <button className="auth-submit" type="submit" disabled={isLoading}>
              {isLoading ? 'Signing in...' : 'Sign in'}
              {!isLoading && <ArrowRight size={19} />}
            </button>
          </form>

          <p className="auth-switch">
            Don't have an account? <Link to="/register">Create account</Link>
          </p>

          <div className="auth-security-note">
            <ShieldCheck size={17} />
            Your financial information is protected.
          </div>
        </div>
      </section>
    </main>
  );
}
