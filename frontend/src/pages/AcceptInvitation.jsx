import React, { useEffect, useState } from 'react';
import { Link, useNavigate, useSearchParams } from 'react-router-dom';
import api from '../api/client';

export default function AcceptInvitation() {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const [password, setPassword] = useState('');
  const [confirmation, setConfirmation] = useState('');
  const [error, setError] = useState('');
  const [complete, setComplete] = useState(false);
  const [token, setToken] = useState(params.get('token') || '');

  useEffect(() => {
    setToken(params.get('token') || '');
  }, [params]);

  async function handleSubmit(event) {
    event.preventDefault();
    setError('');
    if (password !== confirmation) {
      setError('Les mots de passe ne correspondent pas.');
      return;
    }
    try {
      await api.post('/api/v1/auth/accept-invitation', { token, password });
      setComplete(true);
      window.setTimeout(() => navigate('/login', { replace: true }), 1200);
    } catch (requestError) {
      setError(requestError.response?.data?.detail || 'Invitation invalide ou expirée.');
    }
  }

  return (
    <main className="min-h-screen bg-dark-300 grid place-items-center p-6">
      <form onSubmit={handleSubmit} className="card w-full max-w-md space-y-5">
        <h1 className="text-2xl font-bold text-white">Accepter une invitation</h1>
        {complete ? (
          <p className="text-green-400">Compte créé. Redirection vers la connexion…</p>
        ) : (
          <>
            <label className="block text-light-400 text-sm">
              Jeton fourni par l’administrateur
              <input
                required value={token} onChange={(event) => setToken(event.target.value)}
                className="mt-2 w-full rounded-lg bg-dark-300 border border-dark-100 p-3 text-white"
              />
            </label>
            <label className="block text-light-400 text-sm">
              Nouveau mot de passe (12 caractères minimum)
              <input
                required minLength={12} maxLength={256} type="password"
                autoComplete="new-password" value={password}
                onChange={(event) => setPassword(event.target.value)}
                className="mt-2 w-full rounded-lg bg-dark-300 border border-dark-100 p-3 text-white"
              />
            </label>
            <label className="block text-light-400 text-sm">
              Confirmer le mot de passe
              <input
                required minLength={12} maxLength={256} type="password"
                autoComplete="new-password" value={confirmation}
                onChange={(event) => setConfirmation(event.target.value)}
                className="mt-2 w-full rounded-lg bg-dark-300 border border-dark-100 p-3 text-white"
              />
            </label>
            {error && <p role="alert" className="text-red-400">{error}</p>}
            <button disabled={!token} className="btn-primary w-full">Créer le compte</button>
          </>
        )}
        <Link to="/login" className="text-orange-400 text-sm">Retour à la connexion</Link>
      </form>
    </main>
  );
}
