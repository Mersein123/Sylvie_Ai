import React, { useState, useEffect } from 'react';
import { Network, RefreshCw, Eye, List, GitBranch, BarChart3 } from 'lucide-react';
import api from '../api/client';
import TopologyGraph from '../components/topology/TopologyGraph';
import DeviceDetector from '../components/topology/DeviceDetector';
import { useAuth } from '../auth/AuthContext';

const Topology = () => {
  const { user } = useAuth();
  const canOperate = user?.role === 'admin' || user?.role === 'operator';
  const [topology, setTopology] = useState(null);
  const [loading, setLoading] = useState(false);
  const [deepScan, setDeepScan] = useState(false);
  const [error, setError] = useState(null);
  const [view, setView] = useState('graph'); // 'graph' ou 'list'
  const [selectedDevice, setSelectedDevice] = useState(null);

  // Charger la topologie au démarrage
  useEffect(() => {
    const saved = localStorage.getItem('topology');
    if (saved) {
      try {
        setTopology(JSON.parse(saved));
      } catch (e) {
        console.error('Erreur chargement topologie:', e);
      }
    }
  }, []);

  const discoverTopology = async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.post(`/api/v1/topology/discover?deep_scan=${deepScan}`);
      setTopology(response.data);
      // Sauvegarder dans localStorage
      localStorage.setItem('topology', JSON.stringify(response.data));
    } catch (err) {
      setError(err.message || 'Erreur lors de la découverte');
    } finally {
      setLoading(false);
    }
  };

  // Préparer les données pour le graphe
  const getGraphData = () => {
    if (!topology) return { nodes: [], links: [] };
    
    const nodes = topology.devices?.map(device => ({
      id: device.ip,
      hostname: device.hostname || device.ip,
      device_type: device.device_type || 'unknown',
      status: device.status || 'unknown',
      vendor: device.vendor || '',
      mac: device.mac || '',
      os: device.os || '',
      open_ports: device.open_ports || [],
      rtt: device.rtt || null
    })) || [];

    const links = topology.connections?.map(conn => ({
      source: conn.source,
      target: conn.target,
      type: conn.type || 'unknown'
    })) || [];

    return { nodes, links };
  };

  return (
    <div className="space-y-6">
      {/* En-tête */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Topologie réseau</h1>
          <p className="text-light-400 text-sm mt-1">
            Visualisation et détection automatique des équipements
          </p>
        </div>
        {canOperate && <div className="flex flex-wrap gap-3">
          <label className="flex items-center gap-2 text-light-400 text-sm">
            <input
              type="checkbox"
              checked={deepScan}
              onChange={(e) => setDeepScan(e.target.checked)}
              className="w-4 h-4 accent-orange-500"
            />
            Scan approfondi
          </label>
          <button
            onClick={discoverTopology}
            disabled={loading}
            className="btn-primary flex items-center gap-2"
          >
            {loading ? <RefreshCw size={18} className="animate-spin" /> : <Eye size={18} />}
            {loading ? 'Scan en cours...' : 'Découvrir'}
          </button>
        </div>}
      </div>

      {/* Erreur */}
      {error && (
        <div className="card border-red-500/50 bg-red-500/10">
          <p className="text-red-400">Erreur: {error}</p>
        </div>
      )}

      {/* Statistiques */}
      {topology && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="card">
            <p className="text-light-400 text-sm">Appareils</p>
            <p className="text-2xl font-bold text-white">{topology.total_devices || 0}</p>
          </div>
          <div className="card">
            <p className="text-light-400 text-sm">Connexions</p>
            <p className="text-2xl font-bold text-white">{topology.total_connections || 0}</p>
          </div>
          <div className="card">
            <p className="text-light-400 text-sm">En ligne</p>
            <p className="text-2xl font-bold text-green-500">
              {topology.devices?.filter(d => d.status === 'up' || d.status === 'online').length || 0}
            </p>
          </div>
          <div className="card">
            <p className="text-light-400 text-sm">Hors ligne</p>
            <p className="text-2xl font-bold text-red-500">
              {topology.devices?.filter(d => d.status === 'down' || d.status === 'offline').length || 0}
            </p>
          </div>
        </div>
      )}

      {/* Sélecteur de vue */}
      {topology && (
        <div className="flex gap-2">
          <button
            onClick={() => setView('graph')}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm transition-all ${
              view === 'graph'
                ? 'bg-orange-500 text-white'
                : 'bg-dark-200 text-light-400 hover:text-white'
            }`}
          >
            <GitBranch size={16} />
            Vue graphique
          </button>
          <button
            onClick={() => setView('list')}
            className={`flex items-center gap-2 px-4 py-2 rounded-lg text-sm transition-all ${
              view === 'list'
                ? 'bg-orange-500 text-white'
                : 'bg-dark-200 text-light-400 hover:text-white'
            }`}
          >
            <List size={16} />
            Vue liste
          </button>
        </div>
      )}

      {/* Contenu */}
      {topology && (
        <>
          {view === 'graph' ? (
            <TopologyGraph
              data={getGraphData()}
              onNodeClick={(node) => setSelectedDevice(node)}
            />
          ) : (
            <DeviceDetector
              devices={topology.devices || []}
              onDeviceSelect={(device) => setSelectedDevice(device)}
            />
          )}
        </>
      )}

      {/* État vide */}
      {!topology && !loading && (
        <div className="card text-center py-12">
          <Network size={48} className="mx-auto text-light-400 mb-4" />
          <p className="text-light-400 mb-4">
            Cliquez sur "Découvrir" pour scanner le réseau
          </p>
          {canOperate && <button
            onClick={discoverTopology}
            className="btn-primary inline-flex items-center gap-2"
          >
            <Eye size={18} />
            Lancer la découverte
          </button>}
        </div>
      )}

      {/* Modale détails appareil */}
      {selectedDevice && (
        <div
          className="fixed inset-0 bg-black/50 flex items-center justify-center z-50 p-4"
          onClick={() => setSelectedDevice(null)}
        >
          <div
            className="card max-w-md w-full"
            onClick={(e) => e.stopPropagation()}
          >
            <h3 className="text-lg font-semibold text-white mb-3">
              Détails de l'appareil
            </h3>
            <div className="space-y-2 text-sm">
              <p><span className="text-light-400">IP:</span> <span className="text-white">{selectedDevice.ip}</span></p>
              <p><span className="text-light-400">Hostname:</span> <span className="text-white">{selectedDevice.hostname || 'N/A'}</span></p>
              <p><span className="text-light-400">Type:</span> <span className="text-white">{selectedDevice.device_type || 'unknown'}</span></p>
              <p><span className="text-light-400">Statut:</span> <span className="text-white">{selectedDevice.status}</span></p>
              {selectedDevice.vendor && (
                <p><span className="text-light-400">Fabricant:</span> <span className="text-white">{selectedDevice.vendor}</span></p>
              )}
              {selectedDevice.mac && (
                <p><span className="text-light-400">MAC:</span> <span className="text-white font-mono">{selectedDevice.mac}</span></p>
              )}
              {selectedDevice.os && (
                <p><span className="text-light-400">OS:</span> <span className="text-white">{selectedDevice.os}</span></p>
              )}
              {selectedDevice.rtt && (
                <p><span className="text-light-400">Latence:</span> <span className="text-white">{selectedDevice.rtt}ms</span></p>
              )}
              {selectedDevice.open_ports?.length > 0 && (
                <div>
                  <p className="text-light-400 mb-1">Ports ouverts:</p>
                  <div className="flex flex-wrap gap-1">
                    {selectedDevice.open_ports.map((port, i) => (
                      <span key={i} className="text-xs bg-dark-300 px-2 py-0.5 rounded text-white">
                        {port.port}/{port.service}
                      </span>
                    ))}
                  </div>
                </div>
              )}
            </div>
            <button
              className="btn-primary w-full mt-4"
              onClick={() => setSelectedDevice(null)}
            >
              Fermer
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default Topology;