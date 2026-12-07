import React, { useState, useEffect } from 'react';
import { 
  Activity, Play, Square, RefreshCw, Server, Wifi, WifiOff, 
  AlertTriangle, CheckCircle, Clock, Zap, Eye
} from 'lucide-react';
import api from '../api/client';
import { useAuth } from '../auth/AuthContext';

const Monitoring = () => {
  const { user } = useAuth();
  const canOperate = user?.role === 'admin' || user?.role === 'operator';
  const [status, setStatus] = useState(null);
  const [loading, setLoading] = useState(false);
  const [isRunning, setIsRunning] = useState(false);
  const [alerts, setAlerts] = useState([]);
  const [networkInfo, setNetworkInfo] = useState(null);

  useEffect(() => {
    fetchStatus();
    fetchNetworkInfo();
    
    // Rafraîchir toutes les 10 secondes
    const interval = setInterval(() => {
      if (isRunning) {
        fetchStatus();
      }
    }, 10000);
    
    return () => clearInterval(interval);
  }, [isRunning]);

  const fetchStatus = async () => {
    try {
      const response = await api.get('/api/v1/monitoring/status');
      setStatus(response.data);
      setIsRunning(Boolean(response.data.is_running));
    } catch (error) {
      console.error('Erreur:', error);
      setIsRunning(false);
    }
  };

  const fetchNetworkInfo = async () => {
    try {
      const response = await api.get('/api/v1/monitoring/network-info');
      setNetworkInfo(response.data);
    } catch (error) {
      console.error('Erreur:', error);
    }
  };

  const startMonitoring = async () => {
    setLoading(true);
    try {
      await api.post('/api/v1/monitoring/start');
      setIsRunning(true);
      fetchStatus();
    } catch (error) {
      console.error('Erreur:', error);
    } finally {
      setLoading(false);
    }
  };

  const stopMonitoring = async () => {
    setLoading(true);
    try {
      await api.post('/api/v1/monitoring/stop');
      setIsRunning(false);
    } catch (error) {
      console.error('Erreur:', error);
    } finally {
      setLoading(false);
    }
  };

  const rediscoverNetwork = async () => {
    setLoading(true);
    try {
      await api.post('/api/v1/monitoring/rediscover');
      fetchStatus();
    } catch (error) {
      console.error('Erreur:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'online': return 'text-green-500';
      case 'offline': return 'text-red-500';
      case 'degraded': return 'text-yellow-500';
      default: return 'text-gray-500';
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'online': return <CheckCircle size={16} className="text-green-500" />;
      case 'offline': return <WifiOff size={16} className="text-red-500" />;
      case 'degraded': return <AlertTriangle size={16} className="text-yellow-500" />;
      default: return <Wifi size={16} className="text-gray-500" />;
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Monitoring réseau</h1>
          <p className="text-light-400 text-sm mt-1">Surveillance en temps réel de votre réseau</p>
        </div>
        {canOperate && <div className="flex gap-2">
          {!isRunning ? (
            <button
              onClick={startMonitoring}
              disabled={loading}
              className="btn-primary flex items-center gap-2"
            >
              <Play size={18} />
              Démarrer
            </button>
          ) : (
            <button
              onClick={stopMonitoring}
              disabled={loading}
              className="btn-secondary flex items-center gap-2"
            >
              <Square size={18} />
              Arrêter
            </button>
          )}
          <button
            onClick={rediscoverNetwork}
            disabled={loading}
            className="btn-secondary flex items-center gap-2"
          >
            <RefreshCw size={18} className={loading ? 'animate-spin' : ''} />
            Redécouvrir
          </button>
        </div>}
      </div>

      {/* Statut du monitoring */}
      <div className="card">
        <div className="flex items-center gap-3">
          <div className={`w-3 h-3 rounded-full ${isRunning ? 'bg-green-500 animate-pulse' : 'bg-red-500'}`}></div>
          <span className="text-white font-medium">
            {isRunning ? 'Monitoring actif' : 'Monitoring arrêté'}
          </span>
          {isRunning && (
            <span className="text-light-400 text-sm">
              Dernière mise à jour: {status?.last_update ? new Date(status.last_update).toLocaleTimeString() : '...'}
            </span>
          )}
        </div>
      </div>

      {/* Statistiques */}
      {status && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="card">
            <p className="text-light-400 text-sm">Total appareils</p>
            <p className="text-2xl font-bold text-white">{status.total_devices || 0}</p>
          </div>
          <div className="card border-green-500/30">
            <p className="text-light-400 text-sm">En ligne</p>
            <p className="text-2xl font-bold text-green-500">{status.online || 0}</p>
          </div>
          <div className="card border-red-500/30">
            <p className="text-light-400 text-sm">Hors ligne</p>
            <p className="text-2xl font-bold text-red-500">{status.offline || 0}</p>
          </div>
          <div className="card border-orange-500/30">
            <p className="text-light-400 text-sm">Alertes</p>
            <p className="text-2xl font-bold text-orange-500">{status.alerts || 0}</p>
          </div>
        </div>
      )}

      {/* Réseau */}
      {networkInfo && (
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-3">Informations réseau</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <p className="text-light-400 text-sm">Hostname</p>
              <p className="text-white">{networkInfo.hostname}</p>
            </div>
            {networkInfo.gateway && (
              <div>
                <p className="text-light-400 text-sm">Passerelle</p>
                <p className="text-white">{networkInfo.gateway}</p>
              </div>
            )}
            {networkInfo.dns_servers?.length > 0 && (
              <div className="md:col-span-2">
                <p className="text-light-400 text-sm">Serveurs DNS</p>
                <div className="flex flex-wrap gap-2">
                  {networkInfo.dns_servers.map((dns, i) => (
                    <span key={i} className="bg-dark-300 px-3 py-1 rounded-full text-sm text-white">
                      {dns}
                    </span>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Liste des appareils */}
      {status?.devices && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-white">Appareils découverts</h2>
            <span className="text-light-400 text-sm">{Object.keys(status.devices).length} appareils</span>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="text-left text-light-400 text-sm border-b border-dark-100">
                  <th className="pb-2">Statut</th>
                  <th className="pb-2">IP</th>
                  <th className="pb-2">Hostname</th>
                  <th className="pb-2">Type</th>
                  <th className="pb-2">RTT</th>
                  <th className="pb-2">Ports</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(status.devices).map(([ip, device]) => (
                  <tr key={ip} className="border-b border-dark-100 last:border-0">
                    <td className="py-2">
                      <div className="flex items-center gap-2">
                        {getStatusIcon(device.status)}
                        <span className={`text-sm ${getStatusColor(device.status)}`}>
                          {device.status}
                        </span>
                      </div>
                    </td>
                    <td className="py-2 text-white text-sm">{ip}</td>
                    <td className="py-2 text-white text-sm">{device.hostname || ip}</td>
                    <td className="py-2 text-light-400 text-sm">{device.device_type || 'unknown'}</td>
                    <td className="py-2 text-light-400 text-sm">
                      {device.rtt ? `${device.rtt}ms` : '-'}
                    </td>
                    <td className="py-2 text-light-400 text-sm">
                      {device.open_ports?.length || 0}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Alertes récentes */}
      {status?.recent_alerts?.length > 0 && (
        <div className="card">
          <h2 className="text-lg font-semibold text-white mb-3">Alertes récentes</h2>
          <div className="space-y-2 max-h-60 overflow-y-auto">
            {status.recent_alerts.map((alert, i) => (
              <div key={i} className="flex items-start gap-3 p-2 rounded-lg bg-dark-300">
                <AlertTriangle size={16} className="text-orange-500 mt-0.5" />
                <div className="flex-1">
                  <p className="text-white text-sm">{alert.message}</p>
                  <div className="flex gap-3 mt-1">
                    <span className="text-xs text-light-400">{alert.device_ip}</span>
                    <span className="text-xs text-light-400">
                      {new Date(alert.timestamp).toLocaleTimeString()}
                    </span>
                    <span className={`text-xs px-2 py-0.5 rounded-full ${
                      alert.severity === 'critical' ? 'bg-red-500/20 text-red-400' :
                      alert.severity === 'warning' ? 'bg-yellow-500/20 text-yellow-400' :
                      'bg-blue-500/20 text-blue-400'
                    }`}>
                      {alert.severity}
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default Monitoring;