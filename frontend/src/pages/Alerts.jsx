import React, { useState, useEffect } from 'react';
import api from '../api/client';

const Alerts = () => {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    const fetchAlerts = async () => {
      try {
        const response = await api.get('/api/v1/alerts/');
        setAlerts(response.data.alerts || []);
      } catch (requestError) {
        console.error('Erreur:', requestError);
        setError("Impossible de charger les alertes. Vérifiez la connexion à l'API.");
      } finally {
        setLoading(false);
      }
    };
    fetchAlerts();
  }, []);

  if (loading) return <div className="p-6 text-white">Chargement des alertes...</div>;

  return (
    <div className="p-6">
      <h1 className="text-2xl font-bold text-white">Alertes réseau</h1>
      <p className="text-light-400 mt-2">Gestion des alertes réseau</p>
      <div className="mt-4 space-y-3">
        {error ? (
          <p role="alert" className="text-red-400">{error}</p>
        ) : alerts.length === 0 ? (
          <p className="text-light-400">Aucune alerte à afficher</p>
        ) : (
          alerts.map((alert, index) => (
            <div key={index} className="bg-dark-200 p-4 rounded-lg border border-dark-100">
              <p className="text-white font-medium">{alert.message}</p>
              <p className="text-sm text-light-400 mt-1">ID: {alert.id}</p>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default Alerts;