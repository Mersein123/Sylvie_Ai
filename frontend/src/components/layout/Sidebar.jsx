import React from 'react';
import { NavLink } from 'react-router-dom';
import { Map } from 'lucide-react';
import { Settings } from 'lucide-react';
import { History } from 'lucide-react';
import { useAuth } from '../../auth/AuthContext';


import { 
  LayoutDashboard, 
  Server, 
  Activity, 
  Bell, 
  MessageSquare,
  Eye,
  ChevronLeft,
  ChevronRight,
  Network,
  Wifi
} from 'lucide-react';

const Sidebar = ({ open, setOpen }) => {
  const { user } = useAuth();
  const menuItems = [
    { path: '/', icon: LayoutDashboard, label: 'Dashboard' },
    { path: '/devices', icon: Server, label: 'Appareils' },
    { path: '/diagnostics', icon: Activity, label: 'Diagnostics' },
    { path: '/alerts', icon: Bell, label: 'Alertes' },
    { path: '/chat', icon: MessageSquare, label: 'Chat IA' },
    { path: '/monitoring', icon: Eye, label: 'Monitoring' },
    { path: '/topology', icon: Map, label: 'Topologie' },
    { path: '/config', icon: Settings, label: 'Configuration' },
    { path: '/chat-history', icon: History, label: 'Historique' },
    ...(user?.role === 'admin'
      ? [{ path: '/users', icon: Settings, label: 'Utilisateurs' }]
      : []),
  ];

  return (
    <aside className={`fixed top-0 left-0 h-full bg-dark-200 border-r border-dark-100 
                        transition-all duration-300 z-50
                        ${open ? 'w-64' : 'w-20'}`}>
      {/* Header */}
      <div className="flex items-center justify-between p-4 border-b border-dark-100 h-16">
        <div className="flex items-center gap-3">
          <div className="relative">
            <Network size={28} className="text-orange-500" />
            <Wifi size={12} className="text-orange-400 absolute -bottom-1 -right-1" />
          </div>
          {open && (
            <span className="text-xl font-bold bg-gradient-to-r from-orange-500 to-orange-400 bg-clip-text text-transparent">
              NetAI
            </span>
          )}
        </div>
        <button
          onClick={() => setOpen(!open)}
          className="p-1.5 rounded-lg bg-dark-300 border border-dark-100 text-light-400 
                     hover:border-orange-500 hover:text-orange-500 transition-all"
        >
          {open ? <ChevronLeft size={18} /> : <ChevronRight size={18} />}
        </button>
      </div>

      {/* Navigation */}
      <nav className="p-3 space-y-1">
        {menuItems.map((item) => (
          <NavLink
            key={item.path}
            to={item.path}
            className={({ isActive }) => `
              flex items-center gap-3 px-4 py-3 rounded-lg text-light-400
              transition-all duration-300 hover:bg-dark-300 hover:text-white
              ${isActive ? 'bg-orange-500 text-white shadow-orange' : ''}
              ${!open && 'justify-center'}
            `}
          >
            <item.icon size={22} className="flex-shrink-0" />
            {open && <span className="text-sm font-medium">{item.label}</span>}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      {open && (
        <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-dark-100">
          <div className="flex items-center gap-3">
            <div className="status-dot online"></div>
            <div>
              <p className="text-sm font-medium text-white">API Connectée</p>
              <p className="text-xs text-light-400">v1.0.0</p>
            </div>
          </div>
        </div>
      )}
    </aside>
  );
};

export default Sidebar;