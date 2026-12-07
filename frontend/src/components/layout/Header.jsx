import React, { useState } from 'react';
import { Menu, Bell, User, Search, Moon, Sun, LogOut, Settings } from 'lucide-react';
import { useAuth } from '../../auth/AuthContext';

const Header = ({ sidebarOpen, setSidebarOpen }) => {
  const { user, logout } = useAuth();
  const [darkMode, setDarkMode] = useState(true);
  const [showDropdown, setShowDropdown] = useState(false);
  const [logoutError, setLogoutError] = useState('');

  return (
    <header className="h-16 bg-dark-200 border-b border-dark-100 flex items-center justify-between px-6 sticky top-0 z-40">
      <div className="flex items-center gap-4">
        <button
          onClick={() => setSidebarOpen(!sidebarOpen)}
          className="p-2 rounded-lg hover:bg-dark-300 text-light-400 hover:text-white transition-all lg:hidden"
        >
          <Menu size={22} />
        </button>
        <div className="hidden md:flex items-center gap-2 bg-dark-300 rounded-lg px-4 py-2 border border-dark-100 focus-within:border-orange-500 transition-all">
          <Search size={18} className="text-light-400" />
          <input
            type="text"
            placeholder="Rechercher..."
            className="bg-transparent text-white placeholder-light-400 text-sm focus:outline-none w-48"
          />
        </div>
      </div>

      <div className="flex items-center gap-2">
        <button
          onClick={() => setDarkMode(!darkMode)}
          className="p-2 rounded-lg hover:bg-dark-300 text-light-400 hover:text-white transition-all"
        >
          {darkMode ? <Sun size={20} /> : <Moon size={20} />}
        </button>
        
        <button className="p-2 rounded-lg hover:bg-dark-300 text-light-400 hover:text-white transition-all relative">
          <Bell size={20} />
          <span className="absolute top-1 right-1 w-2 h-2 bg-orange-500 rounded-full animate-pulse"></span>
        </button>

        <div className="relative">
          <button
            onClick={() => setShowDropdown(!showDropdown)}
            className="flex items-center gap-2 pl-3 border-l border-dark-100 hover:bg-dark-300 rounded-lg p-1.5 transition-all"
          >
            <div className="w-8 h-8 rounded-full bg-orange-500 flex items-center justify-center text-white font-semibold text-sm">
              {(user?.email || 'U').charAt(0).toUpperCase()}
            </div>
            <span className="text-sm font-medium text-white hidden sm:block">{user?.email}</span>
          </button>

          {showDropdown && (
            <div className="absolute right-0 mt-2 w-48 bg-dark-200 border border-dark-100 rounded-lg shadow-dark py-1 z-50">
              <button className="w-full flex items-center gap-3 px-4 py-2 text-sm text-light-400 hover:bg-dark-300 hover:text-white transition-all">
                <User size={16} />
                Profil
              </button>
              <button className="w-full flex items-center gap-3 px-4 py-2 text-sm text-light-400 hover:bg-dark-300 hover:text-white transition-all">
                <Settings size={16} />
                Paramètres
              </button>
              <hr className="border-dark-100 my-1" />
              <button
                onClick={async () => {
                  try {
                    await logout();
                  } catch {
                    setLogoutError('Session locale terminée; la révocation serveur a échoué.');
                  }
                }}
                className="w-full flex items-center gap-3 px-4 py-2 text-sm text-red-500 hover:bg-dark-300 transition-all"
              >
                <LogOut size={16} />
                Déconnexion
              </button>
              {logoutError && <p role="alert" className="px-4 py-2 text-xs text-red-400">{logoutError}</p>}
            </div>
          )}
        </div>
      </div>
    </header>
  );
};

export default Header;