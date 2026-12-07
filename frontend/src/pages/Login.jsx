import React, { useState } from 'react';
import { Link, useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../auth/AuthContext';

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await login(email, password);
      navigate(location.state?.from || '/', { replace: true });
    } catch (requestError) {
      setError(requestError.response?.data?.detail || 'Connexion impossible.');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <main className="min-h-screen bg-dark-300 grid place-items-center p-6">
      <form onSubmit={handleSubmit} className="card w-full max-w-md space-y-5">
        <div>
          <h1 className="text-2xl font-bold text-white">Connexion à Sylvie AI</h1>
          <p className="text-light-400 text-sm mt-2">Utilisez un compte invité par un administrateur.</p>
        </div>
        {error && <p role="alert" className="text-red-400">{error}</p>}
        <label className="block text-light-400 text-sm">
          Adresse e-mail
          <input
            required type="email" autoComplete="username" value={email}
            onChange={(event) => setEmail(event.target.value)}
            className="mt-2 w-full rounded-lg bg-dark-300 border border-dark-100 p-3 text-white"
          />
        </label>
        <label className="block text-light-400 text-sm">
          Mot de passe
          <input
            required type="password" autoComplete="current-password" value={password}
            onChange={(event) => setPassword(event.target.value)}
            className="mt-2 w-full rounded-lg bg-dark-300 border border-dark-100 p-3 text-white"
          />
        </label>
        <button disabled={submitting} className="btn-primary w-full">
          {submitting ? 'Connexion...' : 'Se connecter'}
        </button>
        <p className="text-light-400 text-xs">Un administrateur doit vous fournir un jeton d’invitation pour créer un compte.</p>
        <Link to="/invite" className="text-orange-400 text-sm">Accepter une invitation</Link>
      </form>
    </main>
  );
}
