import React, { useState } from 'react';
import { 
  Search, Server, Wifi, Shield, Database, Globe, Monitor, 
  HelpCircle, CheckCircle, XCircle, RefreshCw, Cpu, HardDrive
} from 'lucide-react';

const DeviceDetector = ({ devices, onDeviceSelect }) => {
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [sortBy, setSortBy] = useState('ip');

  // Filtrer les appareils
  const filteredDevices = devices
    ?.filter((device) => {
      const matchesFilter = filter === 'all' || device.device_type === filter;
      const matchesSearch = 
        search === '' ||
        device.ip?.includes(search) ||
        device.hostname?.toLowerCase().includes(search.toLowerCase()) ||
        device.vendor?.toLowerCase().includes(search.toLowerCase()) ||
        device.mac?.toLowerCase().includes(search.toLowerCase());
      return matchesFilter && matchesSearch;
    })
    .sort((a, b) => {
      if (sortBy === 'ip') return a.ip.localeCompare(b.ip);
      if (sortBy === 'hostname') return (a.hostname || '').localeCompare(b.hostname || '');
      if (sortBy === 'type') return (a.device_type || '').localeCompare(b.device_type || '');
      if (sortBy === 'status') return (a.status || '').localeCompare(b.status || '');
      return 0;
    });

  // Compter par type
  const deviceCounts = devices?.reduce((acc, device) => {
    const type = device.device_type || 'unknown';
    acc[type] = (acc[type] || 0) + 1;
    return acc;
  }, {}) || {};

  // Icônes par type
  const getDeviceIcon = (type, size = 20) => {
    const icons = {
      'switch': <Server size={size} className="text-orange-500" />,
      'router': <Wifi size={size} className="text-blue-500" />,
      'server': <Server size={size} className="text-green-500" />,
      'firewall': <Shield size={size} className="text-red-500" />,
      'database': <Database size={size} className="text-yellow-500" />,
      'webserver': <Globe size={size} className="text-cyan-500" />,
      'workstation': <Monitor size={size} className="text-purple-500" />,
      'unknown': <HelpCircle size={size} className="text-gray-500" />
    };
    return icons[type] || icons.unknown;
  };

  // Badge de statut
  const getStatusBadge = (status) => {
    const badges = {
      'up': { class: 'bg-green-500/20 text-green-400', label: 'En ligne' },
      'online': { class: 'bg-green-500/20 text-green-400', label: 'En ligne' },
      'down': { class: 'bg-red-500/20 text-red-400', label: 'Hors ligne' },
      'offline': { class: 'bg-red-500/20 text-red-400', label: 'Hors ligne' },
      'degraded': { class: 'bg-yellow-500/20 text-yellow-400', label: 'Dégradé' },
      'unknown': { class: 'bg-gray-500/20 text-gray-400', label: 'Inconnu' }
    };
    const badge = badges[status] || badges.unknown;
    return (
      <span className={`px-2 py-0.5 rounded-full text-xs ${badge.class}`}>
        {badge.label}
      </span>
    );
  };

  // Types d'appareils disponibles
  const deviceTypes = [
    { id: 'all', label: 'Tous', count: devices?.length || 0 },
    { id: 'router', label: 'Routeurs', count: deviceCounts.router || 0 },
    { id: 'switch', label: 'Switchs', count: deviceCounts.switch || 0 },
    { id: 'server', label: 'Serveurs', count: deviceCounts.server || 0 },
    { id: 'firewall', label: 'Firewalls', count: deviceCounts.firewall || 0 },
    { id: 'workstation', label: 'Postes', count: deviceCounts.workstation || 0 },
    { id: 'unknown', label: 'Inconnus', count: deviceCounts.unknown || 0 }
  ];

  return (
    <div className="space-y-4">
      {/* Filtres et recherche */}
      <div className="card">
        <div className="flex flex-col gap-4">
          {/* Barre de recherche */}
          <div className="flex gap-3">
            <div className="flex-1 relative">
              <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-light-400" />
              <input
                type="text"
                className="input-orange pl-10 w-full"
                placeholder="Rechercher par IP, hostname, fabricant, MAC..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
              />
            </div>
            <select
              value={sortBy}
              onChange={(e) => setSortBy(e.target.value)}
              className="input-orange w-40"
            >
              <option value="ip">Trier par IP</option>
              <option value="hostname">Trier par nom</option>
              <option value="type">Trier par type</option>
              <option value="status">Trier par statut</option>
            </select>
          </div>

          {/* Filtres par type */}
          <div className="flex flex-wrap gap-2">
            {deviceTypes.map((type) => (
              <button
                key={type.id}
                onClick={() => setFilter(type.id)}
                className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-sm transition-all ${
                  filter === type.id
                    ? 'bg-orange-500 text-white'
                    : 'bg-dark-300 text-light-400 hover:text-white'
                }`}
              >
                {type.id !== 'all' && getDeviceIcon(type.id, 14)}
                {type.label}
                <span className={`text-xs ${filter === type.id ? 'text-white/80' : 'text-light-400'}`}>
                  ({type.count})
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Liste des appareils */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {filteredDevices?.length === 0 ? (
          <div className="col-span-full card text-center py-12">
            <Search size={48} className="mx-auto text-light-400 mb-4" />
            <p className="text-light-400">Aucun appareil trouvé</p>
          </div>
        ) : (
          filteredDevices?.map((device, index) => (
            <div
              key={index}
              className="card hover:border-orange-500 cursor-pointer transition-all"
              onClick={() => onDeviceSelect && onDeviceSelect(device)}
            >
              {/* En-tête */}
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-3">
                  <div className="p-2 rounded-lg bg-dark-300">
                    {getDeviceIcon(device.device_type, 24)}
                  </div>
                  <div>
                    <p className="text-white font-medium truncate">
                      {device.hostname || device.ip}
                    </p>
                    <p className="text-light-400 text-xs">{device.ip}</p>
                  </div>
                </div>
                {getStatusBadge(device.status)}
              </div>

              {/* Informations */}
              <div className="space-y-1 text-xs">
                {device.device_type && device.device_type !== 'unknown' && (
                  <p className="text-light-400">
                    <span className="text-white">Type:</span> {device.device_type}
                  </p>
                )}
                {device.vendor && (
                  <p className="text-light-400">
                    <span className="text-white">Fabricant:</span> {device.vendor}
                  </p>
                )}
                {device.mac && (
                  <p className="text-light-400 font-mono text-xs">
                    <span className="text-white">MAC:</span> {device.mac}
                  </p>
                )}
                {device.os && (
                  <p className="text-light-400">
                    <span className="text-white">OS:</span> {device.os}
                  </p>
                )}
                {device.rtt && (
                  <p className="text-light-400">
                    <span className="text-white">Latence:</span> {device.rtt}ms
                  </p>
                )}
              </div>

              {/* Ports ouverts */}
              {device.open_ports?.length > 0 && (
                <div className="mt-3 pt-3 border-t border-dark-100">
                  <p className="text-light-400 text-xs mb-1">Ports ouverts ({device.open_ports.length})</p>
                  <div className="flex flex-wrap gap-1">
                    {device.open_ports.slice(0, 5).map((port, i) => (
                      <span
                        key={i}
                        className="text-xs bg-dark-300 px-2 py-0.5 rounded text-white hover:bg-orange-500 transition-all"
                        title={port.service}
                      >
                        {port.port}
                      </span>
                    ))}
                    {device.open_ports.length > 5 && (
                      <span className="text-xs text-light-400">
                        +{device.open_ports.length - 5}
                      </span>
                    )}
                  </div>
                </div>
              )}
            </div>
          ))
        )}
      </div>

      {/* Résumé */}
      {filteredDevices?.length > 0 && (
        <div className="card">
          <div className="flex items-center justify-between">
            <p className="text-light-400 text-sm">
              {filteredDevices.length} appareil{filteredDevices.length > 1 ? 's' : ''} affiché{filteredDevices.length > 1 ? 's' : ''}
            </p>
            <div className="flex gap-4 text-xs">
              <span className="flex items-center gap-1 text-green-500">
                <CheckCircle size={12} />
                {filteredDevices.filter(d => d.status === 'up' || d.status === 'online').length} en ligne
              </span>
              <span className="flex items-center gap-1 text-red-500">
                <XCircle size={12} />
                {filteredDevices.filter(d => d.status === 'down' || d.status === 'offline').length} hors ligne
              </span>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default DeviceDetector;