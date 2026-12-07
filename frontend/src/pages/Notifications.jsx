import React, { useState, useEffect } from 'react';
import { Mail, Send, CheckCircle, XCircle, Settings, Loader2, AlertTriangle } from 'lucide-react';
import api from '../api/client';

const Notifications = () => {
  const [config, setConfig] = useState(null);
  const [loading, setLoading] = useState(false);
  const [testEmail, setTestEmail] = useState('');
  const [testResult, setTestResult] = useState(null);
  const [alertTest, setAlertTest] = useState({
    severity: 'critical',
    message: 'Test d\'alerte critique',
    device_ip: '192.168.1.100',
    device_name: 'test-device'
  });
  const [alertResult, setAlertResult] = useState(null);

  useEffect(() => {
    loadConfig();
  }, []);

  const loadConfig = async () => {
    try {
      const response = await api.get('/api/v1/notifications/config');
      setConfig(response.data);
    } catch (error) {
      console.error('Erreur chargement config:', error);
    }
  };

  const handleTestEmail = async () => {
    if (!testEmail) return;
    setLoading(true);
    setTestResult(null);
    try {
      const response = await api.post('/api/v1/notifications/test', { email: testEmail });
      setTestResult({ type: 'success', message: response.data.message });
    } catch (error) {
      setTestResult({ 
        type: 'error', 
        message: error.response?.data?.detail || error.message 
      });
    } finally {
      setLoading(false);
    }
  };

  const handleTestAlert = async () => {
    setLoading(true);
    setAlertResult(null);
    try {
      const response = await api.post('/api/v1/notifications/alert/test', alertTest);
      setAlertResult({ 
        type: response.data.status === 'success' ? 'success' : 'warning',
        message: response.data.status === 'success' 
          ? 'Alerte envoyée avec succès' 
          : 'Alerte non notifiée (cooldown ou désactivé)',
        data: response.data.result
      });
    } catch (error) {
      setAlertResult({ 
        type: 'error', 
        message: error.response?.data?.detail || error.message 
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Notifications</h1>
        <p className="text-light-400 text-sm mt-1">
          Configuration des notifications email pour les alertes
        </p>
      </div>

      {/* Configuration actuelle */}
      {config && (
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Settings size={20} className="text-orange-500" />
            Configuration actuelle
          </h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-light-400 text-sm">Statut</p>
              <p className={`font-medium ${config.enabled ? 'text-green-500' : 'text-red-500'}`}>
                {config.enabled ? '✅ Activé' : '❌ Désactivé'}
              </p>
            </div>
            <div>
              <p className="text-light-400 text-sm">SMTP</p>
              <p className="text-white font-medium">{config.smtp_host}:{config.smtp_port}</p>
            </div>
            <div>
              <p className="text-light-400 text-sm">Expéditeur</p>
              <p className="text-white font-medium text-sm">{config.from_email}</p>
            </div>
            <div>
              <p className="text-light-400 text-sm">Critique uniquement</p>
              <p className="text-white font-medium">{config.critical_only ? 'Oui' : 'Non'}</p>
            </div>
          </div>
          
          {config.recipients?.length > 0 && (
            <div className="mt-4 pt-4 border-t border-dark-100">
              <p className="text-light-400 text-sm mb-2">Destinataires</p>
              <div className="flex flex-wrap gap-2">
                {config.recipients.map((email, i) => (
                  <span key={i} className="badge-orange">{email}</span>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Test Email */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <Mail size={20} className="text-orange-500" />
            Test d'email
          </h2>
          
          <div className="space-y-4">
            <div>
              <label className="text-light-400 text-sm block mb-1">Adresse email</label>
              <input
                type="email"
                className="input-orange w-full"
                placeholder="admin@example.com"
                value={testEmail}
                onChange={(e) => setTestEmail(e.target.value)}
              />
            </div>

            <button
              onClick={handleTestEmail}
              disabled={loading || !testEmail}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
              Envoyer un email de test
            </button>

            {testResult && (
              <div className={`p-3 rounded-lg ${
                testResult.type === 'success' 
                  ? 'bg-green-500/10 border border-green-500/50' 
                  : 'bg-red-500/10 border border-red-500/50'
              }`}>
                <div className="flex items-center gap-2">
                  {testResult.type === 'success' 
                    ? <CheckCircle size={16} className="text-green-500" />
                    : <XCircle size={16} className="text-red-500" />}
                  <p className={testResult.type === 'success' ? 'text-green-400' : 'text-red-400'}>
                    {testResult.message}
                  </p>
                </div>
              </div>
            )}
          </div>
        </div>

        {/* Test Alerte */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
            <AlertTriangle size={20} className="text-orange-500" />
            Test d'alerte
          </h2>
          
          <div className="space-y-4">
            <div>
              <label className="text-light-400 text-sm block mb-1">Sévérité</label>
              <select
                className="input-orange w-full"
                value={alertTest.severity}
                onChange={(e) => setAlertTest({...alertTest, severity: e.target.value})}
              >
                <option value="critical">Critique</option>
                <option value="warning">Avertissement</option>
                <option value="info">Information</option>
              </select>
            </div>

            <div>
              <label className="text-light-400 text-sm block mb-1">Message</label>
              <input
                type="text"
                className="input-orange w-full"
                value={alertTest.message}
                onChange={(e) => setAlertTest({...alertTest, message: e.target.value})}
              />
            </div>

            <div>
              <label className="text-light-400 text-sm block mb-1">IP de l'appareil</label>
              <input
                type="text"
                className="input-orange w-full"
                value={alertTest.device_ip}
                onChange={(e) => setAlertTest({...alertTest, device_ip: e.target.value})}
              />
            </div>

            <button
              onClick={handleTestAlert}
              disabled={loading}
              className="btn-primary w-full flex items-center justify-center gap-2"
            >
              {loading ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
              Tester l'alerte
            </button>

            {alertResult && (
              <div className={`p-3 rounded-lg ${
                alertResult.type === 'success' 
                  ? 'bg-green-500/10 border border-green-500/50' 
                  : alertResult.type === 'warning'
                  ? 'bg-yellow-500/10 border border-yellow-500/50'
                  : 'bg-red-500/10 border border-red-500/50'
              }`}>
                <p className={
                  alertResult.type === 'success' ? 'text-green-400' :
                  alertResult.type === 'warning' ? 'text-yellow-400' : 'text-red-400'
                }>
                  {alertResult.message}
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Notifications;