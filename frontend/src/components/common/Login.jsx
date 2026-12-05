
import React, { useState } from 'react';
import { ShieldCheck, Lock, User, AlertCircle } from 'lucide-react';
import { loginAdmin } from '../../api/auth';

export function Login({ onLogin }) {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event) => {
    event.preventDefault();
    setError('');
    setLoading(true);

    try {
      const result = await loginAdmin(username, password);
      onLogin(result.username);
    } catch (err) {
      setError(
        err.message.includes('(401)')
          ? 'Invalid username or password.'
          : 'Unable to connect. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <form className="login-card" onSubmit={handleSubmit}>
        <div className="login-icon">
          <ShieldCheck size={38} />
        </div>

        <h1>TRAPSENSE</h1>
        <p className="login-subtitle">Adaptive Cyber Deception System</p>

        <h2>Admin Login</h2>
        <p className="login-description">
          Sign in to access your security monitoring dashboard.
        </p>

        <label htmlFor="username">Username</label>
        <div className="login-input">
          <User size={18} />
          <input
            id="username"
            type="text"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
            placeholder="Enter username"
            autoComplete="username"
            required
          />
        </div>

        <label htmlFor="password">Password</label>
        <div className="login-input">
          <Lock size={18} />
          <input
            id="password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            placeholder="Enter password"
            autoComplete="current-password"
            required
          />
        </div>

        {error && (
          <div className="login-error">
            <AlertCircle size={17} />
            <span>{error}</span>
          </div>
        )}

        <button className="login-button" type="submit" disabled={loading}>
          {loading ? 'Signing in...' : 'Sign In'}
        </button>

        <p className="login-footer">
          Authorized administrator access only
        </p>
      </form>
    </div>
  );
}
