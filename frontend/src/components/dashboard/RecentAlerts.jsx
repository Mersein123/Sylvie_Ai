import React from 'react';
import { AlertCircle, CheckCircle, Clock } from 'lucide-react';

const RecentAlerts = () => {
  const alerts = [
    { id: 1, severity: 'critical', message: 'Switch Core 01 hors ligne', time: 'Il y a 5 min', resolved: false },
    { id: 2, severity: 'warning', message: 'CPU élevée sur Firewall', time: 'Il y a 15 min', resolved: false },
    { id: 3, severity: 'info', message: 'Mise à jour disponible', time: 'Il y a 1h', resolved: true },
    { id: 4, severity: 'critical', message: 'Perte de paquets sur VLAN 10', time: 'Il y a 2h', resolved: true },
  ];

  const severityColors = {
    critical: 'bg-red-500',
    warning: 'bg-yellow-500',
    info: 'bg-blue-500',
  };

  return (
    <div className="space-y-3">
      {alerts.map((alert) => (
        <div key={alert.id} className="flex items-start gap-3 p-2 rounded-lg hover:bg-dark-300 transition-all">
          <div className={`w-2 h-2 rounded-full mt-2 ${severityColors[alert.severity]}`}></div>
          <div className="flex-1 min-w-0">
            <p className="text-sm text-white truncate">{alert.message}</p>
            <div className="flex items-center gap-3 mt-1">
              <span className="text-xs text-light-400">{alert.time}</span>
              {alert.resolved ? (
                <span className="flex items-center gap-1 text-xs text-green-500">
                  <CheckCircle size={12} />
                  Résolu
                </span>
              ) : (
                <span className="flex items-center gap-1 text-xs text-orange-500">
                  <Clock size={12} />
                  En cours
                </span>
              )}
            </div>
          </div>
          {!alert.resolved && (
            <button className="text-xs text-orange-500 hover:text-orange-400 transition-colors whitespace-nowrap mt-1">
              Résoudre
            </button>
          )}
        </div>
      ))}
      <button className="w-full text-center text-sm text-orange-500 hover:text-orange-400 transition-colors pt-2 border-t border-dark-100">
        Voir toutes les alertes →
      </button>
    </div>
  );
};

export default RecentAlerts;