import React, { useState } from 'react';
import { Activity, Wifi, Terminal, Globe, Search, Loader2 } from 'lucide-react';
import api from '../api/client';
import { useAuth } from '../auth/AuthContext';

const Diagnostics = () => {
  const { user } = useAuth();
  const canOperate = user?.role === 'admin' || user?.role === 'operator';
  const [target, setTarget] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [tool, setTool] = useState('ping');

  const tools = [
    { id: 'ping', label: 'Ping', icon: Wifi },
    { id: 'traceroute', label: 'Traceroute', icon: Terminal },
    { id: 'portscan', label: 'Port Scan', icon: Search },
    { id: 'dns', label: 'DNS Lookup', icon: Globe },
  ];

  const handleRun = async () => {
    if (!target.trim()) return;
    setLoading(true);
    setResult(null);

    try {
      let response;
      switch (tool) {
        case 'ping':
          response = await api.post('/api/v1/diagnostics/ping', { target, count: 4 });
          break;
        case 'traceroute':
          response = await api.post('/api/v1/diagnostics/traceroute', { target });
          break;
        case 'portscan':
          response = await api.post('/api/v1/diagnostics/portscan', { target });
          break;
        case 'dns':
          response = await api.post('/api/v1/diagnostics/dns', { hostname: target });
          break;
        default:
          return;
      }
      setResult(response.data);
    } catch (error) {
      setResult({ error: error.message });
    } finally {
      setLoading(false);
    }
  };

  const renderResult = () => {
    if (!result) return null;

    if (result.error) {
      return (
        <div className="bg-red-500/10 border border-red-500 p-4 rounded-lg">
          <p className="text-red-400">Erreur: {result.error}</p>
        </div>
      );
    }

    switch (tool) {
      case 'ping':
        return (
          <div className="space-y-2">
            <div className="grid grid-cols-2 gap-4 mb-4">
              <div className="bg-dark-300 p-3 rounded-lg">
                <p className="text-light-400 text-sm">RTT Moyen</p>
                <p className="text-white text-xl font-bold">{result.rtt_avg || 'N/A'} ms</p>
              </div>
              <div className="bg-dark-300 p-3 rounded-lg">
                <p className="text-light-400 text-sm">Perte de paquets</p>
                <p className={`text-xl font-bold ${result.packet_loss > 0 ? 'text-red-500' : 'text-green-500'}`}>
                  {result.packet_loss}%
                </p>
              </div>
            </div>
            <div className="bg-dark-300 p-3 rounded-lg">
              <p className="text-light-400 text-sm mb-2">Détails</p>
              {result.results?.map((r, i) => (
                <div key={i} className="flex justify-between py-1 border-b border-dark-100 last:border-0">
                  <span className="text-sm text-light-400">Paquet {r.sequence}</span>
                  <span className={`text-sm ${r.success ? 'text-green-500' : 'text-red-500'}`}>
                    {r.success ? `${r.rtt} ms` : 'Échec'}
                  </span>
                </div>
              ))}
            </div>
          </div>
        );

      case 'traceroute':
        return (
          <div className="bg-dark-300 p-3 rounded-lg">
            <p className="text-light-400 text-sm mb-2">Hops trouvés: {result.total_hops}</p>
            <div className="space-y-1 max-h-60 overflow-y-auto">
              {result.hops?.map((hop, i) => (
                <div key={i} className="flex items-center gap-3 text-sm py-1 border-b border-dark-100 last:border-0">
                  <span className="text-light-400 w-8">{hop.hop}</span>
                  <span className="text-white flex-1">{hop.ip}</span>
                  <span className="text-light-400">{hop.rtt ? `${hop.rtt} ms` : '*'}</span>
                </div>
              ))}
            </div>
          </div>
        );

      case 'portscan':
        return (
          <div className="bg-dark-300 p-3 rounded-lg">
            <p className="text-light-400 text-sm mb-2">Ports ouverts: {result.open_ports}</p>
            <div className="space-y-1 max-h-60 overflow-y-auto">
              {result.results?.map((port, i) => (
                <div key={i} className="flex items-center gap-3 text-sm py-1 border-b border-dark-100 last:border-0">
                  <span className="text-light-400 w-16">{port.port}</span>
                  <span className={`flex-1 ${port.state === 'open' ? 'text-green-500' : 'text-red-500'}`}>
                    {port.state}
                  </span>
                  <span className="text-light-400">{port.service}</span>
                </div>
              ))}
            </div>
          </div>
        );

      case 'dns':
        return (
          <div className="bg-dark-300 p-3 rounded-lg space-y-2">
            <div>
              <p className="text-light-400 text-sm">Hostname</p>
              <p className="text-white">{result.hostname}</p>
            </div>
            {result.ipv4?.length > 0 && (
              <div>
                <p className="text-light-400 text-sm">IPv4</p>
                {result.ipv4.map((ip, i) => (
                  <p key={i} className="text-white">{ip}</p>
                ))}
              </div>
            )}
            {result.ipv6?.length > 0 && (
              <div>
                <p className="text-light-400 text-sm">IPv6</p>
                {result.ipv6.map((ip, i) => (
                  <p key={i} className="text-white text-sm">{ip}</p>
                ))}
              </div>
            )}
          </div>
        );

      default:
        return <pre className="bg-dark-300 p-3 rounded-lg text-sm">{JSON.stringify(result, null, 2)}</pre>;
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-white">Diagnostics réseau</h1>
        <p className="text-light-400 text-sm mt-1">Outils de diagnostic réseau en temps réel</p>
      </div>

      <div className="card">
        {!canOperate && <p className="text-light-400 text-sm mb-4">Les diagnostics sont réservés aux rôles Opérateur et Administrateur.</p>}
        <div className="flex flex-wrap gap-2 mb-4">
          {tools.map((t) => {
            const Icon = t.icon;
            return (
              <button
                key={t.id}
                onClick={() => setTool(t.id)}
                disabled={!canOperate}
                className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm transition-all ${
                  tool === t.id
                    ? 'bg-orange-500 text-white'
                    : 'bg-dark-300 text-light-400 hover:text-white'
                }`}
              >
                <Icon size={16} />
                {t.label}
              </button>
            );
          })}
        </div>

        <div className="flex gap-3">
          <input
            type="text"
            className="input-orange flex-1"
            placeholder="Entrez une IP ou un hostname..."
            value={target}
            onChange={(e) => setTarget(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleRun()}
            disabled={!canOperate}
          />
          <button
            className="btn-primary flex items-center gap-2"
            onClick={handleRun}
            disabled={!canOperate || loading || !target.trim()}
          >
            {loading ? <Loader2 size={18} className="animate-spin" /> : <Activity size={18} />}
            {loading ? 'En cours...' : 'Exécuter'}
          </button>
        </div>
      </div>

      {result && (
        <div className="card animate-fade-in">
          <h2 className="text-lg font-semibold text-white mb-3">Résultat</h2>
          {renderResult()}
        </div>
      )}
    </div>
  );
};

export default Diagnostics;