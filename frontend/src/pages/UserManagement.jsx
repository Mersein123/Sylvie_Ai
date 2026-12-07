import React, { useEffect, useState } from 'react';
import api from '../api/client';
import { useAuth } from '../auth/AuthContext';

const roleLabels = {
  admin: 'Administrateur',
  operator: 'Opérateur',
  viewer: 'Lecteur',
};

export default function UserManagement() {
  const { user } = useAuth();
  const [users, setUsers] = useState([]);
  const [email, setEmail] = useState('');
  const [role, setRole] = useState('viewer');
  const [invitationToken, setInvitationToken] = useState('');
  const [error, setError] = useState('');

  async function loadUsers() {
    const { data } = await api.get('/api/v1/auth/users');
    setUsers(data.users);
  }

  useEffect(() => {
    loadUsers().catch(() => setError('Impossible de charger les comptes.'));
  }, []);

  async function invite(event) {
    event.preventDefault();
    setError('');
    setInvitationToken('');
    try {
      const { data } = await api.post('/api/v1/auth/invitations', { email, role });
      setInvitationToken(data.invitation_token);
      setEmail('');
      await loadUsers();
    } catch (requestError) {
      setError(requestError.response?.data?.detail || 'Impossible de créer l’invitation.');
    }
  }

  async function updateUser(account, field, value) {
    setError('');
    try {
      await api.patch(`/api/v1/auth/users/${account.id}`, { [field]: value });
      await loadUsers();
    } catch (requestError) {
      setError(requestError.response?.data?.detail || 'Impossible de modifier ce compte.');
    }
  }

  return (
    <section className="space-y-6">
      <header>
        <h1 className="text-2xl font-bold text-white">Comptes et invitations</h1>
        <p className="text-light-400 text-sm mt-1">Les invitations expirent après 24 heures et ne sont affichées qu’une seule fois.</p>
      </header>
      <form onSubmit={invite} className="card grid gap-4 md:grid-cols-[1fr_180px_auto]">
        <input
          required type="email" value={email} onChange={(event) => setEmail(event.target.value)}
          placeholder="Adresse e-mail" className="rounded-lg bg-dark-300 border border-dark-100 p-3 text-white"
        />
        <select value={role} onChange={(event) => setRole(event.target.value)} className="rounded-lg bg-dark-300 border border-dark-100 p-3 text-white">
          {Object.entries(roleLabels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
        </select>
        <button className="btn-primary">Créer une invitation</button>
      </form>
      {invitationToken && (
        <div className="card border-orange-500/50 space-y-2">
          <p className="text-orange-300 font-semibold">Copiez et transmettez ce jeton par un canal sûr. Il ne sera plus affiché.</p>
          <code className="block break-all select-all text-white">{invitationToken}</code>
          <a
            href={`/invite?token=${encodeURIComponent(invitationToken)}`}
            className="inline-block text-orange-400 text-sm"
          >
            Ouvrir la page d’acceptation
          </a>
        </div>
      )}
      {error && <p role="alert" className="text-red-400">{error}</p>}
      <div className="card overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="text-light-400"><tr><th className="p-3">E-mail</th><th className="p-3">Rôle</th><th className="p-3">État</th></tr></thead>
          <tbody>
            {users.map((account) => (
              <tr key={account.id} className="border-t border-dark-100">
                <td className="p-3 text-white">{account.email}{account.id === user.id ? ' (vous)' : ''}</td>
                <td className="p-3">
                  <select
                    value={account.role} disabled={account.id === user.id}
                    onChange={(event) => updateUser(account, 'role', event.target.value)}
                    className="rounded bg-dark-300 border border-dark-100 p-2 text-white"
                  >
                    {Object.entries(roleLabels).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
                  </select>
                </td>
                <td className="p-3">
                  <button
                    disabled={account.id === user.id}
                    onClick={() => updateUser(account, 'is_active', !account.is_active)}
                    className="text-orange-400 disabled:text-light-400"
                  >
                    {account.is_active ? 'Actif — désactiver' : 'Désactivé — activer'}
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}
