import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  Server, Wifi, WifiOff, Bell, Activity, MessageSquare,
  TrendingUp, TrendingDown, Clock, AlertTriangle, CheckCircle,
  Network, Eye, RefreshCw, ArrowRight, Zap, Shield
} from 'lucide-react';
import api from '../api/client';

const Dashboard = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    totalDevices: 0,
    onlineDevices: 0,
    offlineDevices: 0,
    degradedDevices: 0,
    alerts: 0,
    criticalAlerts: 0,
    diagnostics: 0,
    chatSessions: 0,
    chatMessages: 0
  });
  const [devices, setDevices] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [topology, setTopology] = useState(null);
  const [monitoringStatus, setMonitoringStatus] = useState(null);

  useEffect(() => {
    fetchDashboardData();
    
    // Rafraîchir toutes les 30 secondes
    const interval = setInterval(fetchDashboardData, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchDashboardData = async () => {
    try {
      // Appels parallèles
      const [
        monitoringRes,
        devicesRes,
        alertsRes,
        chatStatsRes,
        topologyRes
      ] = await Promise.allSettled([
        api.get('/api/v1/monitoring/status'),
        api.get('/api/v1/monitoring/devices'),
        api.get('/api/v1/monitoring/alerts'),
        api.get('/api/v1/chat-history/stats'),
        api.get('/api/v1/topology/status')
      ]);

      // Traiter le monitoring
      if (monitoringRes.status === 'fulfilled' && monitoringRes.value.data) {
        const data = monitoringRes.value.data;
        setMonitoringStatus(data);
        setStats(prev => ({
          ...prev,
          totalDevices: data.total_devices || 0,
          onlineDevices: data.online || 0,
          offlineDevices: data.offline || 0,
          degradedDevices: data.degraded || 0,
          alerts: data.alerts || 0
        }));
      }

      // Traiter les appareils
      if (devicesRes.status === 'fulfilled' && devicesRes.value.data) {
        const deviceList = Object.entries(devicesRes.value.data.devices || {}).map(([ip, data]) => ({
          ip,
          ...data
        }));
        setDevices(deviceList);
      }

      // Traiter les alertes
      if (alertsRes.status === 'fulfilled' && alertsRes.value.data) {
        const alertList = alertsRes.value.data.alerts || [];
        setAlerts(alertList);
        setStats(prev => ({
          ...prev,
          criticalAlerts: alertList.filter(a => a.severity === 'critical').length
        }));
      }

      // Traiter les stats de chat
      if (chatStatsRes.status === 'fulfilled' && chatStatsRes.value.data) {
        const chatStats = chatStatsRes.value.data;
        setStats(prev => ({
          ...prev,
          chatSessions: chatStats.total_sessions || 0,
          chatMessages: chatStats.total_messages || 0
        }));
      }

      // Traiter la topologie
      if (topologyRes.status === 'fulfilled' && topologyRes.value.data) {
        setTopology(topologyRes.value.data);
      }

    } catch (error) {
      console.error('Erreur chargement dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const getStatusColor = (status) => {
    switch (status) {
      case 'online':
      case 'up': return 'text-green-500';
      case 'offline':
      case 'down': return 'text-red-500';
      case 'degraded': return 'text-yellow-500';
      default: return 'text-gray-500';
    }
  };

  const getStatusBg = (status) => {
    switch (status) {
      case 'online':
      case 'up': return 'bg-green-500/20';
      case 'offline':
      case 'down': return 'bg-red-500/20';
      case 'degraded': return 'bg-yellow-500/20';
      default: return 'bg-gray-500/20';
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <div className="text-center">
          <RefreshCw size={48} className="text-orange-500 animate-spin mx-auto mb-4" />
          <p className="text-light-400">Chargement du dashboard...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* En-tête */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Tableau de bord</h1>
          <p className="text-light-400 text-sm mt-1">
            Vue d'ensemble de votre réseau en temps réel
          </p>
        </div>
        <button
          onClick={fetchDashboardData}
          className="btn-secondary flex items-center gap-2"
        >
          <RefreshCw size={18} />
          Rafraîchir
        </button>
      </div>

      {/* Statistiques principales */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        {/* Appareils */}
        <div 
          className="card cursor-pointer hover:border-orange-500 transition-all"
          onClick={() => navigate('/devices')}
        >
          <div className="flex items-start justify-between">
            <div>
              <p className="text-light-400 text-sm">Appareils</p>
              <p className="text-3xl font-bold text-white mt-1">{stats.totalDevices}</p>
              <p className="text-xs text-light-400 mt-1">
                {stats.onlineDevices} en ligne
              </p>
            </div>
            <div className="p-3 rounded-xl bg-orange-500/20 text-orange-500">
              <Server size={22} />
            </div>
          </div>
        </div>

        {/* En ligne */}
        <div 
          className="card cursor-pointer hover:border-green-500 transition-all"
          onClick={() => navigate('/monitoring')}
        >
          <div className="flex items-start justify-between">
            <div>
              <p className="text-light-400 text-sm">En ligne</p>
              <p className="text-3xl font-bold text-green-500 mt-1">{stats.onlineDevices}</p>
              <p className="text-xs text-light-400 mt-1">
                {stats.totalDevices > 0 
                  ? Math.round((stats.onlineDevices / stats.totalDevices) * 100)
                  : 0}% disponible
              </p>
            </div>
            <div className="p-3 rounded-xl bg-green-500/20 text-green-500">
              <Wifi size={22} />
            </div>
          </div>
        </div>

        {/* Alertes */}
        <div 
          className="card cursor-pointer hover:border-red-500 transition-all"
          onClick={() => navigate('/alerts')}
        >
          <div className="flex items-start justify-between">
            <div>
              <p className="text-light-400 text-sm">Alertes</p>
              <p className="text-3xl font-bold text-red-500 mt-1">{stats.alerts}</p>
              <p className="text-xs text-light-400 mt-1">
                {stats.criticalAlerts} critiques
              </p>
            </div>
            <div className="p-3 rounded-xl bg-red-500/20 text-red-500">
              <Bell size={22} />
            </div>
          </div>
        </div>

        {/* Chat */}
        <div 
          className="card cursor-pointer hover:border-purple-500 transition-all"
          onClick={() => navigate('/chat-history')}
        >
          <div className="flex items-start justify-between">
            <div>
              <p className="text-light-400 text-sm">Conversations</p>
              <p className="text-3xl font-bold text-purple-500 mt-1">{stats.chatSessions}</p>
              <p className="text-xs text-light-400 mt-1">
                {stats.chatMessages} messages
              </p>
            </div>
            <div className="p-3 rounded-xl bg-purple-500/20 text-purple-500">
              <MessageSquare size={22} />
            </div>
          </div>
        </div>
      </div>

      {/* Statut du monitoring */}
      {monitoringStatus && (
        <div className="card">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className={`w-3 h-3 rounded-full ${
                monitoringStatus.is_running ? 'bg-green-500 animate-pulse' : 'bg-red-500'
              }`}></div>
              <div>
                <p className="text-white font-medium">
                  Monitoring {monitoringStatus.is_running ? 'actif' : 'arrêté'}
                </p>
                <p className="text-light-400 text-xs">
                  Dernière mise à jour: {
                    monitoringStatus.last_update 
                      ? new Date(monitoringStatus.last_update).toLocaleTimeString()
                      : 'Jamais'
                  }
                </p>
              </div>
            </div>
            <div className="flex gap-4 text-sm">
              <div className="text-center">
                <p className="text-green-500 font-bold">{stats.onlineDevices}</p>
                <p className="text-light-400 text-xs">En ligne</p>
              </div>
              <div className="text-center">
                <p className="text-yellow-500 font-bold">{stats.degradedDevices}</p>
                <p className="text-light-400 text-xs">Dégradés</p>
              </div>
              <div className="text-center">
                <p className="text-red-500 font-bold">{stats.offlineDevices}</p>
                <p className="text-light-400 text-xs">Hors ligne</p>
              </div>
            </div>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Appareils récents */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-white flex items-center gap-2">
              <Server size={20} className="text-orange-500" />
              Appareils
            </h2>
            <button
              onClick={() => navigate('/devices')}
              className="text-orange-500 text-sm hover:text-orange-400 flex items-center gap-1"
            >
              Voir tout <ArrowRight size={14} />
            </button>
          </div>

          {devices.length === 0 ? (
            <div className="text-center py-8">
              <Server size={32} className="mx-auto text-light-400 mb-2" />
              <p className="text-light-400 text-sm">Aucun appareil détecté</p>
              <button
                onClick={() => navigate('/monitoring')}
                className="btn-primary text-sm mt-3"
              >
                Démarrer la découverte
              </button>
            </div>
          ) : (
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {devices.slice(0, 5).map((device, index) => (
                <div
                  key={index}
                  className="flex items-center justify-between p-2 rounded-lg bg-dark-300 hover:bg-dark-100 transition-all cursor-pointer"
                  onClick={() => navigate('/devices')}
                >
                  <div className="flex items-center gap-3">
                    <div className={`p-2 rounded-lg ${getStatusBg(device.status)}`}>
                      {device.status === 'online' || device.status === 'up' ? (
                        <Wifi size={16} className="text-green-500" />
                      ) : (
                        <WifiOff size={16} className="text-red-500" />
                      )}
                    </div>
                    <div>
                      <p className="text-white text-sm font-medium">
                        {device.hostname || device.ip}
                      </p>
                      <p className="text-light-400 text-xs">{device.ip}</p>
                    </div>
                  </div>
                  <div className="text-right">
                    <p className={`text-xs ${getStatusColor(device.status)}`}>
                      {device.status}
                    </p>
                    {device.rtt && (
                      <p className="text-light-400 text-xs">{device.rtt}ms</p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Alertes récentes */}
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-white flex items-center gap-2">
              <Bell size={20} className="text-orange-500" />
              Alertes récentes
            </h2>
            <button
              onClick={() => navigate('/alerts')}
              className="text-orange-500 text-sm hover:text-orange-400 flex items-center gap-1"
            >
              Voir tout <ArrowRight size={14} />
            </button>
          </div>

          {alerts.length === 0 ? (
            <div className="text-center py-8">
              <CheckCircle size={32} className="mx-auto text-green-500 mb-2" />
              <p className="text-light-400 text-sm">Aucune alerte</p>
              <p className="text-light-400 text-xs mt-1">Tout va bien !</p>
            </div>
          ) : (
            <div className="space-y-2 max-h-64 overflow-y-auto">
              {alerts.slice(0, 5).map((alert, index) => (
                <div
                  key={index}
                  className="flex items-start gap-3 p-2 rounded-lg bg-dark-300"
                >
                  <div className={`p-1.5 rounded-full ${
                    alert.severity === 'critical' ? 'bg-red-500/20' :
                    alert.severity === 'warning' ? 'bg-yellow-500/20' :
                    'bg-blue-500/20'
                  }`}>
                    <AlertTriangle size={14} className={
                      alert.severity === 'critical' ? 'text-red-500' :
                      alert.severity === 'warning' ? 'text-yellow-500' :
                      'text-blue-500'
                    } />
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-white text-sm truncate">{alert.message}</p>
                    <div className="flex items-center gap-2 mt-1">
                      <span className="text-light-400 text-xs">
                        {alert.device_ip}
                      </span>
                      <span className="text-light-400 text-xs">
                        {alert.timestamp 
                          ? new Date(alert.timestamp).toLocaleTimeString()
                          : 'N/A'}
                      </span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Actions rapides */}
      <div className="card">
        <h2 className="text-lg font-semibold text-white mb-4 flex items-center gap-2">
          <Zap size={20} className="text-orange-500" />
          Actions rapides
        </h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <button
            onClick={() => navigate('/monitoring')}
            className="p-4 rounded-lg bg-dark-300 hover:bg-orange-500/20 border border-dark-100 hover:border-orange-500 transition-all text-left"
          >
            <Eye size={24} className="text-orange-500 mb-2" />
            <p className="text-white font-medium text-sm">Monitoring</p>
            <p className="text-light-400 text-xs mt-1">Surveiller le réseau</p>
          </button>

          <button
            onClick={() => navigate('/diagnostics')}
            className="p-4 rounded-lg bg-dark-300 hover:bg-blue-500/20 border border-dark-100 hover:border-blue-500 transition-all text-left"
          >
            <Activity size={24} className="text-blue-500 mb-2" />
            <p className="text-white font-medium text-sm">Diagnostics</p>
            <p className="text-light-400 text-xs mt-1">Ping, Traceroute, Scan</p>
          </button>

          <button
            onClick={() => navigate('/topology')}
            className="p-4 rounded-lg bg-dark-300 hover:bg-green-500/20 border border-dark-100 hover:border-green-500 transition-all text-left"
          >
            <Network size={24} className="text-green-500 mb-2" />
            <p className="text-white font-medium text-sm">Topologie</p>
            <p className="text-light-400 text-xs mt-1">Voir le réseau</p>
          </button>

          <button
            onClick={() => navigate('/chat')}
            className="p-4 rounded-lg bg-dark-300 hover:bg-purple-500/20 border border-dark-100 hover:border-purple-500 transition-all text-left"
          >
            <MessageSquare size={24} className="text-purple-500 mb-2" />
            <p className="text-white font-medium text-sm">Chat IA</p>
            <p className="text-light-400 text-xs mt-1">Demander conseil</p>
          </button>
        </div>
      </div>

      {/* Topologie rapide */}
      {topology && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-lg font-semibold text-white flex items-center gap-2">
              <Network size={20} className="text-orange-500" />
              Topologie du réseau
            </h2>
            <button
              onClick={() => navigate('/topology')}
              className="text-orange-500 text-sm hover:text-orange-400 flex items-center gap-1"
            >
              Voir la topologie <ArrowRight size={14} />
            </button>
          </div>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center p-3 rounded-lg bg-dark-300">
              <p className="text-2xl font-bold text-white">{topology.devices_count || 0}</p>
              <p className="text-light-400 text-xs">Appareils</p>
            </div>
            <div className="text-center p-3 rounded-lg bg-dark-300">
              <p className="text-2xl font-bold text-white">{topology.connections_count || 0}</p>
              <p className="text-light-400 text-xs">Connexions</p>
            </div>
            <div className="text-center p-3 rounded-lg bg-dark-300">
              <p className="text-2xl font-bold text-white">
                {topology.last_scan 
                  ? new Date(topology.last_scan).toLocaleDateString()
                  : 'Jamais'}
              </p>
              <p className="text-light-400 text-xs">Dernier scan</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;