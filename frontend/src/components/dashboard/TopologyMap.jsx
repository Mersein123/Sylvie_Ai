import React from 'react';
import { Network, Wifi, Server, Router } from 'lucide-react';

const TopologyMap = () => {
  const nodes = [
    { id: 1, name: 'Internet', icon: Network, x: 50, y: 10, color: 'orange' },
    { id: 2, name: 'Firewall', icon: Router, x: 50, y: 30, color: 'red' },
    { id: 3, name: 'Switch Core', icon: Server, x: 25, y: 55, color: 'blue' },
    { id: 4, name: 'Switch Core', icon: Server, x: 75, y: 55, color: 'blue' },
    { id: 5, name: 'Switch Access', icon: Server, x: 10, y: 80, color: 'green' },
    { id: 6, name: 'Switch Access', icon: Server, x: 40, y: 80, color: 'green' },
    { id: 7, name: 'Switch Access', icon: Server, x: 60, y: 80, color: 'green' },
    { id: 8, name: 'Switch Access', icon: Server, x: 90, y: 80, color: 'green' },
  ];

  return (
    <div className="relative w-full h-64 bg-dark-300 rounded-lg overflow-hidden">
      <div className="absolute inset-0 opacity-10">
        <div className="w-full h-full bg-gradient-to-r from-orange-500/20 to-transparent"></div>
      </div>
      
      {/* Lignes de connexion */}
      <svg className="absolute inset-0 w-full h-full">
        <line x1="50%" y1="12%" x2="50%" y2="30%" stroke="#FF6B00" strokeWidth="2" strokeDasharray="4" opacity="0.5" />
        <line x1="50%" y1="32%" x2="25%" y2="55%" stroke="#FF6B00" strokeWidth="2" strokeDasharray="4" opacity="0.5" />
        <line x1="50%" y1="32%" x2="75%" y2="55%" stroke="#FF6B00" strokeWidth="2" strokeDasharray="4" opacity="0.5" />
        <line x1="25%" y1="57%" x2="10%" y2="78%" stroke="#FF6B00" strokeWidth="2" opacity="0.3" />
        <line x1="25%" y1="57%" x2="40%" y2="78%" stroke="#FF6B00" strokeWidth="2" opacity="0.3" />
        <line x1="75%" y1="57%" x2="60%" y2="78%" stroke="#FF6B00" strokeWidth="2" opacity="0.3" />
        <line x1="75%" y1="57%" x2="90%" y2="78%" stroke="#FF6B00" strokeWidth="2" opacity="0.3" />
      </svg>

      {/* Noeuds */}
      {nodes.map((node) => {
        const Icon = node.icon;
        const colorClasses = {
          orange: 'bg-orange-500',
          red: 'bg-red-500',
          blue: 'bg-blue-500',
          green: 'bg-green-500',
        };

        return (
          <div
            key={node.id}
            className="absolute transform -translate-x-1/2 -translate-y-1/2 text-center"
            style={{ left: `${node.x}%`, top: `${node.y}%` }}
          >
            <div className={`w-12 h-12 rounded-full ${colorClasses[node.color] || 'bg-orange-500'} 
                            flex items-center justify-center mx-auto shadow-lg animate-pulse-orange`}>
              <Icon size={20} className="text-white" />
            </div>
            <p className="text-xs text-light-400 mt-1 whitespace-nowrap">{node.name}</p>
          </div>
        );
      })}

      {/* Légende */}
      <div className="absolute bottom-2 right-2 flex gap-3 text-xs bg-dark-200/90 p-2 rounded-lg border border-dark-100">
        <div className="flex items-center gap-1">
          <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
          <span className="text-light-400">Connecté</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-2 h-2 bg-red-500 rounded-full"></div>
          <span className="text-light-400">Hors ligne</span>
        </div>
      </div>
    </div>
  );
};

export default TopologyMap;