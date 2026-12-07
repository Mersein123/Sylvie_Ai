import React, { useState, useEffect } from 'react';
import { 
  Network, Save, Play, TestTube, CheckCircle, XCircle, 
  Loader2, Settings, Shield, Wifi, Server, RefreshCw, 
  Trash2, Edit, Plus, AlertCircle
} from 'lucide-react';
import api from '../api/client';
import { useAuth } from '../auth/AuthContext';

const NetworkConfig = () => {
  const { user } = useAuth();
  const canEdit = user?.role === 'admin';
  const canOperate = canEdit || user?.role === 'operator';
  const [configs, setConfigs] = useState([]);
  const [activeConfig, setActiveConfig] = useState(null);
  const [loading, setLoading] = useState(false);
  const [testing, setTesting] = useState(false);
  const [starting, setStarting] = useState(false);
  const [testResult, setTestResult] = useState(null);
  const [startResult, setStartResult] = useState(null);
  const [message, setMessage] = useState(null);
  const [editingId, setEditingId] = useState(null);

  const [formData, setFormData] = useState({
    name: 'Réseau principal',
    network_cidr: '',
    gateway: '',
    dns_servers: [],
    ssh_username: '',
    ssh_password: '',
    ssh_port: 22,
    snmp_community: '',
    snmp_version: '2c',
    telnet_username: '',
    telnet_password: '',
    telnet_port: 23,
    scan_interval: 30,
    deep_scan: false,
    auto_discovery: true,
    auto_monitoring: true,
    ignore_ips: [],
    llm_enabled: true,
    llm_context: ''
  });

  useEffect(() => {
    loadConfigs();
  }, []);

  const loadConfigs = async () => {
    try {
      const [configsRes, activeRes] = await Promise.all([
        api.get('/api/v1/config/'),
        api.get('/api/v1/config/active').catch(() => ({ data: null }))
      ]);
      setConfigs(configsRes.data.configs || []);
      setActiveConfig(activeRes.data);
    } catch (error) {
      console.error('Erreur chargement configs:', error);
    }
  };

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: type === 'checkbox' ? checked : value
    }));
  };

  const handleSave = async () => {
    setLoading(true);
    setMessage(null);
    const configPayload = {
      ...formData,
      ssh_password: formData.ssh_password || undefined,
      telnet_password: formData.telnet_password || undefined,
      snmp_community: formData.snmp_community || undefined,
    };
    try {
      if (editingId) {
        await api.put(`/api/v1/config/${editingId}`, configPayload);
        setMessage({ type: 'success', text: 'Configuration mise à jour' });
      } else {
        await api.post('/api/v1/config/', configPayload);
        setMessage({ type: 'success', text: 'Configuration créée' });
      }
      await loadConfigs();
      setEditingId(null);
    } catch (error) {
      setMessage({ type: 'error', text: error.response?.data?.detail || error.message });
    } finally {
      setLoading(false);
    }
  };

  const handleTest = async () => {
    setTesting(true);
    setTestResult(null);
    try {
      const response = await api.post('/api/v1/config/test', {
        network_cidr: formData.network_cidr,
        gateway: formData.gateway
      });
      setTestResult(response.data);
    } catch (error) {
      setTestResult({ error: error.response?.data?.detail || error.message });
    } finally {
      setTesting(false);
    }
  };

  const handleStartControl = async () => {
    setStarting(true);
    setStartResult(null);
    try {
      const response = await api.post('/api/v1/config/start');
      setStartResult(response.data);
    } catch (error) {
      setStartResult({ error: error.response?.data?.detail || error.message });
    } finally {
      setStarting(false);
    }
  };

  const handleEdit = (config) => {
    setFormData({
      name: config.name,
      network_cidr: config.network_cidr,
      gateway: config.gateway || '',
      dns_servers: config.dns_servers || [],
      ssh_username: config.ssh_username || '',
      ssh_password: '',
      ssh_port: config.ssh_port || 22,
      snmp_community: '',
      snmp_version: config.snmp_version || '2c',
      telnet_username: config.telnet_username || '',
      telnet_password: '',
      telnet_port: config.telnet_port || 23,
      scan_interval: config.scan_interval || 30,
      deep_scan: config.deep_scan || false,
      auto_discovery: config.auto_discovery ?? true,
      auto_monitoring: config.auto_monitoring ?? true,
      ignore_ips: config.ignore_ips || [],
      llm_enabled: config.llm_enabled ?? true,
      llm_context: config.llm_context || ''
    });
    setEditingId(config.id);
  };

  const handleActivate = async (configId) => {
    try {
      await api.post(`/api/v1/config/${configId}/activate`);
      await loadConfigs();
      setMessage({ type: 'success', text: 'Configuration activée' });
    } catch (error) {
      setMessage({ type: 'error', text: error.message });
    }
  };

  const handleDelete = async (configId) => {
    if (!window.confirm('Supprimer cette configuration ?')) return;
    try {
      await api.delete(`/api/v1/config/${configId}`);
      await loadConfigs();
      setMessage({ type: 'success', text: 'Configuration supprimée' });
    } catch (error) {
      setMessage({ type: 'error', text: error.message });
    }
  };

  return (
    <div className="space-y-6">
      {/* En-tête */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Configuration réseau</h1>
          <p className="text-light-400 text-sm mt-1">
            Configurez les paramètres pour permettre au LLM de contrôler le réseau
          </p>
        </div>
        {canOperate && <button
          onClick={handleStartControl}
          disabled={starting || !activeConfig}
          className="btn-primary flex items-center gap-2"
        >
          {starting ? <Loader2 size={18} className="animate-spin" /> : <Play size={18} />}
          {starting ? 'Démarrage...' : 'Démarrer le contrôle'}
        </button>}
      </div>

      {/* Message */}
      {message && (
        <div className={`card ${
          message.type === 'success' 
            ? 'border-green-500/50 bg-green-500/10' 
            : 'border-red-500/50 bg-red-500/10'
        }`}>
          <div className="flex items-center gap-2">
            {message.type === 'success' 
              ? <CheckCircle size={18} className="text-green-500" /> 
              : <XCircle size={18} className="text-red-500" />}
            <p className={message.type === 'success' ? 'text-green-400' : 'text-red-400'}>
              {message.text}
            </p>
          </div>
        </div>
      )}

      {/* Configuration active */}
      {activeConfig && (
        <div className="card border-orange-500/50">
          <div className="flex items-center gap-3 mb-4">
            <div className="w-3 h-3 rounded-full bg-green-500 animate-pulse"></div>
            <h2 className="text-lg font-semibold text-white">Configuration active</h2>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-light-400 text-sm">Réseau</p>
              <p className="text-white font-medium">{activeConfig.network_cidr}</p>
            </div>
            <div>
              <p className="text-light-400 text-sm">Passerelle</p>
              <p className="text-white font-medium">{activeConfig.gateway || 'N/A'}</p>
            </div>
            <div>
              <p className="text-light-400 text-sm">Appareils</p>
              <p className="text-white font-medium">{activeConfig.devices_count || 0}</p>
            </div>
            <div>
              <p className="text-light-400 text-sm">Dernier scan</p>
              <p className="text-white font-medium text-sm">
                {activeConfig.last_scan 
                  ? new Date(activeConfig.last_scan).toLocaleString() 
                  : 'Jamais'}
              </p>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Formulaire */}
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-4">
            {editingId ? 'Modifier la configuration' : 'Nouvelle configuration'}
          </h2>
          {!canEdit && <p className="text-light-400 text-sm mb-4">Mode lecture seule : seuls les administrateurs peuvent modifier la configuration.</p>}
          
          <div className="space-y-4">
            {/* Informations principales */}
            <div>
              <label className="text-light-400 text-sm block mb-1">Nom du réseau</label>
              <input
                type="text"
                name="name"
                value={formData.name}
                onChange={handleChange}
                disabled={!canEdit}
                className="input-orange w-full"
                placeholder="Réseau principal"
              />
            </div>

            <div>
              <label className="text-light-400 text-sm block mb-1">
                Réseau (CIDR) <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                name="network_cidr"
                value={formData.network_cidr}
                onChange={handleChange}
                disabled={!canEdit}
                className="input-orange w-full"
                placeholder="192.168.1.0/24"
              />
              <p className="text-light-400 text-xs mt-1">
                Exemple: 192.168.1.0/24, 10.0.0.0/8, 172.16.0.0/12
              </p>
            </div>

            <div>
              <label className="text-light-400 text-sm block mb-1">Passerelle</label>
              <input
                type="text"
                name="gateway"
                value={formData.gateway}
                onChange={handleChange}
                disabled={!canEdit}
                className="input-orange w-full"
                placeholder="192.168.1.1"
              />
            </div>

            <div>
              <label className="text-light-400 text-sm block mb-1">Serveurs DNS</label>
              <input
                type="text"
                value={formData.dns_servers.join(', ')}
                onChange={(e) => setFormData(prev => ({
                  ...prev,
                  dns_servers: e.target.value.split(',').map(s => s.trim()).filter(Boolean)
                }))}
                disabled={!canEdit}
                className="input-orange w-full"
                placeholder="8.8.8.8, 1.1.1.1"
              />
            </div>

            {/* Options de scan */}
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="text-light-400 text-sm block mb-1">Intervalle (sec)</label>
                <input
                  type="number"
                  name="scan_interval"
                  value={formData.scan_interval}
                  onChange={handleChange}
                  disabled={!canEdit}
                  className="input-orange w-full"
                  min="5"
                  max="3600"
                />
              </div>
            </div>

            {/* Options */}
            <div className="space-y-2">
              <label className="flex items-center gap-2 text-light-400 text-sm">
                <input
                  type="checkbox"
                  name="deep_scan"
                  checked={formData.deep_scan}
                  onChange={handleChange}
                  disabled={!canEdit}
                  className="w-4 h-4 accent-orange-500"
                />
                Scan approfondi (traceroute)
              </label>
              <label className="flex items-center gap-2 text-light-400 text-sm">
                <input
                  type="checkbox"
                  name="auto_discovery"
                  checked={formData.auto_discovery}
                  onChange={handleChange}
                  disabled={!canEdit}
                  className="w-4 h-4 accent-orange-500"
                />
                Découverte automatique
              </label>
              <label className="flex items-center gap-2 text-light-400 text-sm">
                <input
                  type="checkbox"
                  name="auto_monitoring"
                  checked={formData.auto_monitoring}
                  onChange={handleChange}
                  disabled={!canEdit}
                  className="w-4 h-4 accent-orange-500"
                />
                Monitoring automatique
              </label>
              <label className="flex items-center gap-2 text-light-400 text-sm">
                <input
                  type="checkbox"
                  name="llm_enabled"
                  checked={formData.llm_enabled}
                  onChange={handleChange}
                  disabled={!canEdit}
                  className="w-4 h-4 accent-orange-500"
                />
                Analyse LLM activée
              </label>
            </div>

            {/* Credentials */}
            <details className="border border-dark-100 rounded-lg">
              <summary className="p-3 cursor-pointer text-light-400 hover:text-white">
                🔐 Credentials (optionnel)
              </summary>
              <div className="p-3 space-y-3 border-t border-dark-100">
                <div>
                  <label className="text-light-400 text-sm block mb-1">SSH Username</label>
                  <input
                    type="text"
                    name="ssh_username"
                    value={formData.ssh_username}
                    onChange={handleChange}
                    disabled={!canEdit}
                    className="input-orange w-full"
                    placeholder="admin"
                  />
                </div>
                <div>
                  <label className="text-light-400 text-sm block mb-1">SSH Password</label>
                  <input
                    type="password"
                    name="ssh_password"
                    value={formData.ssh_password}
                    onChange={handleChange}
                    disabled={!canEdit}
                    className="input-orange w-full"
                    placeholder="••••••••"
                  />
                </div>
                <div>
                  <label className="text-light-400 text-sm block mb-1">SNMP Community</label>
                  <input
                    type="text"
                    name="snmp_community"
                    value={formData.snmp_community}
                    onChange={handleChange}
                    disabled={!canEdit}
                    className="input-orange w-full"
                    placeholder="Laissez vide pour conserver la valeur existante"
                  />
                </div>
              </div>
            </details>

            {/* Boutons */}
            <div className="flex gap-3">
              {canEdit && <button
                onClick={handleSave}
                disabled={loading}
                className="btn-primary flex-1 flex items-center justify-center gap-2"
              >
                {loading ? <Loader2 size={18} className="animate-spin" /> : <Save size={18} />}
                {editingId ? 'Mettre à jour' : 'Enregistrer'}
              </button>}
              {canOperate && <button
                onClick={handleTest}
                disabled={testing}
                className="btn-secondary flex items-center gap-2"
              >
                {testing ? <Loader2 size={18} className="animate-spin" /> : <TestTube size={18} />}
                Tester
              </button>}
              {editingId && (
                <button
                  onClick={() => {
                    setEditingId(null);
                    setFormData({
                      name: 'Réseau principal',
                      network_cidr: '',
                      gateway: '',
                      dns_servers: [],
                      ssh_username: '',
                      ssh_password: '',
                      ssh_port: 22,
                      snmp_community: '',
                      snmp_version: '2c',
                      telnet_username: '',
                      telnet_password: '',
                      telnet_port: 23,
                      scan_interval: 30,
                      deep_scan: false,
                      auto_discovery: true,
                      auto_monitoring: true,
                      ignore_ips: [],
                      llm_enabled: true,
                      llm_context: ''
                    });
                  }}
                  className="btn-secondary"
                >
                  Annuler
                </button>
              )}
            </div>
          </div>
        </div>

        {/* Résultats */}
        <div className="space-y-6">
          {/* Résultat du test */}
          {testResult && (
            <div className="card">
              <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                <TestTube size={20} className="text-orange-500" />
                Résultat du test
              </h2>
              {testResult.error ? (
                <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-3">
                  <p className="text-red-400 text-sm">{testResult.error}</p>
                </div>
              ) : (
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <CheckCircle size={16} className="text-green-500" />
                    <span className="text-white text-sm">
                      Réseau: {testResult.network}
                    </span>
                  </div>
                  {testResult.gateway && (
                    <div className="flex items-center gap-2">
                      {testResult.gateway.reachable 
                        ? <CheckCircle size={16} className="text-green-500" />
                        : <XCircle size={16} className="text-red-500" />}
                      <span className="text-white text-sm">
                        Passerelle: {testResult.gateway.ip} 
                        {testResult.gateway.rtt && ` (${testResult.gateway.rtt}ms)`}
                      </span>
                    </div>
                  )}
                  <div className="flex items-center gap-2">
                    <Server size={16} className="text-orange-500" />
                    <span className="text-white text-sm">
                      Appareils trouvés: {testResult.devices_found}
                    </span>
                  </div>
                  {testResult.devices?.length > 0 && (
                    <div className="mt-3 pt-3 border-t border-dark-100">
                      <p className="text-light-400 text-xs mb-2">Premiers appareils:</p>
                      <div className="space-y-1">
                        {testResult.devices.slice(0, 5).map((device, i) => (
                          <div key={i} className="flex items-center gap-2 text-xs">
                            <div className={`w-2 h-2 rounded-full ${
                              device.status === 'up' ? 'bg-green-500' : 'bg-red-500'
                            }`}></div>
                            <span className="text-white">{device.ip}</span>
                            <span className="text-light-400">
                              {device.hostname || 'N/A'}
                            </span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}

          {/* Résultat du démarrage */}
          {startResult && (
            <div className="card">
              <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
                <Play size={20} className="text-orange-500" />
                Contrôle réseau
              </h2>
              {startResult.error ? (
                <div className="bg-red-500/10 border border-red-500/50 rounded-lg p-3">
                  <p className="text-red-400 text-sm">{startResult.error}</p>
                </div>
              ) : (
                <div className="space-y-3">
                  <p className="text-green-400 text-sm">
                    ✅ Contrôle démarré sur {startResult.network}
                  </p>
                  {startResult.steps?.map((step, i) => (
                    <div key={i} className="flex items-center gap-2 text-sm">
                      {step.status === 'success' ? (
                        <CheckCircle size={16} className="text-green-500" />
                      ) : step.status === 'started' ? (
                        <Loader2 size={16} className="text-orange-500 animate-spin" />
                      ) : (
                        <XCircle size={16} className="text-red-500" />
                      )}
                      <span className="text-white capitalize">{step.step}</span>
                      {step.devices_found !== undefined && (
                        <span className="text-light-400">({step.devices_found} appareils)</span>
                      )}
                      {step.connections_found !== undefined && (
                        <span className="text-light-400">({step.connections_found} connexions)</span>
                      )}
                    </div>
                  ))}
                  {startResult.llm_analysis?.analysis && (
                    <div className="mt-3 pt-3 border-t border-dark-100">
                      <p className="text-light-400 text-xs mb-2">🤖 Analyse LLM:</p>
                      <p className="text-white text-sm whitespace-pre-wrap">
                        {startResult.llm_analysis.analysis}
                      </p>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}

          {/* Configurations existantes */}
          {configs.length > 0 && (
            <div className="card">
              <h2 className="text-lg font-semibold text-white mb-4">Configurations existantes</h2>
              <div className="space-y-3">
                {configs.map((config) => (
                  <div
                    key={config.id}
                    className={`p-3 rounded-lg border transition-all ${
                      config.is_active
                        ? 'border-orange-500 bg-orange-500/10'
                        : 'border-dark-100 bg-dark-300'
                    }`}
                  >
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="text-white font-medium flex items-center gap-2">
                          {config.name}
                          {config.is_active && (
                            <span className="badge-orange text-xs">Active</span>
                          )}
                        </p>
                        <p className="text-light-400 text-sm">{config.network_cidr}</p>
                        {config.gateway && (
                          <p className="text-light-400 text-xs">GW: {config.gateway}</p>
                        )}
                      </div>
                      <div className="flex gap-1">
                        {canEdit && !config.is_active && (
                          <button
                            onClick={() => handleActivate(config.id)}
                            className="p-1.5 rounded hover:bg-dark-100 text-light-400 hover:text-green-500 transition-all"
                            title="Activer"
                          >
                            <Play size={14} />
                          </button>
                        )}
                        {canEdit && <button
                          onClick={() => handleEdit(config)}
                          className="p-1.5 rounded hover:bg-dark-100 text-light-400 hover:text-orange-500 transition-all"
                          title="Modifier"
                        >
                          <Edit size={14} />
                        </button>}
                        {canEdit && <button
                          onClick={() => handleDelete(config.id)}
                          className="p-1.5 rounded hover:bg-dark-100 text-light-400 hover:text-red-500 transition-all"
                          title="Supprimer"
                        >
                          <Trash2 size={14} />
                        </button>}
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default NetworkConfig;