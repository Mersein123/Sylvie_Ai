import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { 
  MessageSquare, Trash2, Eye, Clock, Search, RefreshCw,
  ChevronRight, User, Bot, Calendar, BarChart3, MessageCircle, Play
} from 'lucide-react';
import api from '../api/client';

const ChatHistory = () => {
  const navigate = useNavigate();
  const [sessions, setSessions] = useState([]);
  const [stats, setStats] = useState(null);
  const [selectedSession, setSelectedSession] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [search, setSearch] = useState('');

  useEffect(() => {
    loadSessions();
  }, []);

  const loadSessions = async () => {
    setLoading(true);
    try {
      const response = await api.get('/api/v1/chat-history/sessions');
      setSessions(response.data.sessions || []);
      setStats(response.data.stats);
    } catch (error) {
      console.error('Erreur:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadSession = async (sessionId) => {
    try {
      const response = await api.get(`/api/v1/chat-history/sessions/${sessionId}`);
      setSelectedSession(response.data.session);
      setMessages(response.data.messages || []);
    } catch (error) {
      console.error('Erreur:', error);
    }
  };

  // 🆕 Continuer la conversation dans le chat
  const continueSession = (sessionId) => {
    localStorage.setItem('chat_session_id', sessionId);
    navigate('/chat');
  };

  const deleteSession = async (sessionId) => {
    if (!window.confirm('Supprimer cette conversation ?')) return;
    try {
      await api.delete(`/api/v1/chat-history/sessions/${sessionId}`);
      loadSessions();
      if (selectedSession?.session_id === sessionId) {
        setSelectedSession(null);
        setMessages([]);
      }
    } catch (error) {
      console.error('Erreur:', error);
    }
  };

  const clearSession = async (sessionId) => {
    if (!window.confirm('Effacer tous les messages de cette conversation ?')) return;
    try {
      await api.post(`/api/v1/chat-history/sessions/${sessionId}/clear`);
      loadSession(sessionId);
      loadSessions();
    } catch (error) {
      console.error('Erreur:', error);
    }
  };

  const filteredSessions = sessions.filter(s =>
    s.title?.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <div className="space-y-6">
      {/* En-tête */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-white">Historique de chat</h1>
          <p className="text-light-400 text-sm mt-1">
            Consultez et gérez vos conversations
          </p>
        </div>
        <div className="flex gap-2">
          <button
            onClick={() => navigate('/chat')}
            className="btn-primary flex items-center gap-2"
          >
            <MessageCircle size={18} />
            Nouveau chat
          </button>
          <button
            onClick={loadSessions}
            disabled={loading}
            className="btn-secondary flex items-center gap-2"
          >
            <RefreshCw size={18} className={loading ? 'animate-spin' : ''} />
            Rafraîchir
          </button>
        </div>
      </div>

      {/* Statistiques */}
      {stats && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <MessageSquare size={16} className="text-orange-500" />
              <p className="text-light-400 text-sm">Sessions</p>
            </div>
            <p className="text-2xl font-bold text-white">{stats.total_sessions}</p>
          </div>
          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <User size={16} className="text-blue-500" />
              <p className="text-light-400 text-sm">Messages user</p>
            </div>
            <p className="text-2xl font-bold text-white">{stats.user_messages}</p>
          </div>
          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <Bot size={16} className="text-green-500" />
              <p className="text-light-400 text-sm">Réponses IA</p>
            </div>
            <p className="text-2xl font-bold text-white">{stats.assistant_messages}</p>
          </div>
          <div className="card">
            <div className="flex items-center gap-2 mb-2">
              <BarChart3 size={16} className="text-purple-500" />
              <p className="text-light-400 text-sm">Moy./session</p>
            </div>
            <p className="text-2xl font-bold text-white">{stats.avg_messages_per_session}</p>
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Liste des sessions */}
        <div className="lg:col-span-1">
          <div className="card">
            <div className="mb-4">
              <div className="relative">
                <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-light-400" />
                <input
                  type="text"
                  className="input-orange pl-9 w-full"
                  placeholder="Rechercher..."
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                />
              </div>
            </div>

            <div className="space-y-2 max-h-[600px] overflow-y-auto">
              {loading ? (
                <div className="text-center py-8 text-light-400">Chargement...</div>
              ) : filteredSessions.length === 0 ? (
                <div className="text-center py-8">
                  <MessageSquare size={32} className="mx-auto text-light-400 mb-2" />
                  <p className="text-light-400 text-sm">Aucune conversation</p>
                </div>
              ) : (
                filteredSessions.map((session) => (
                  <div
                    key={session.id}
                    className={`p-3 rounded-lg cursor-pointer transition-all ${
                      selectedSession?.session_id === session.session_id
                        ? 'bg-orange-500/20 border border-orange-500'
                        : 'bg-dark-300 border border-dark-100 hover:border-orange-500/50'
                    }`}
                    onClick={() => loadSession(session.session_id)}
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="flex-1 min-w-0">
                        <p className="text-white text-sm font-medium truncate">
                          {session.title || 'Sans titre'}
                        </p>
                        <div className="flex items-center gap-2 mt-1">
                          <Clock size={12} className="text-light-400" />
                          <span className="text-xs text-light-400">
                            {session.last_message_at 
                              ? new Date(session.last_message_at).toLocaleDateString()
                              : 'N/A'}
                          </span>
                          <span className="text-xs text-light-400">
                            {session.message_count} msg
                          </span>
                        </div>
                      </div>
                      <div className="flex gap-1">
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            continueSession(session.session_id);
                          }}
                          className="p-1 rounded hover:bg-dark-100 text-light-400 hover:text-orange-500 transition-all"
                          title="Continuer"
                        >
                          <Play size={14} />
                        </button>
                        <button
                          onClick={(e) => {
                            e.stopPropagation();
                            deleteSession(session.session_id);
                          }}
                          className="p-1 rounded hover:bg-dark-100 text-light-400 hover:text-red-500 transition-all"
                          title="Supprimer"
                        >
                          <Trash2 size={14} />
                        </button>
                      </div>
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        </div>

        {/* Détail de la session */}
        <div className="lg:col-span-2">
          <div className="card h-full">
            {selectedSession ? (
              <>
                <div className="flex items-center justify-between mb-4 pb-4 border-b border-dark-100">
                  <div>
                    <h2 className="text-lg font-semibold text-white">
                      {selectedSession.title}
                    </h2>
                    <p className="text-light-400 text-xs mt-1">
                      Créée le {new Date(selectedSession.created_at).toLocaleString()}
                    </p>
                  </div>
                  <div className="flex gap-2">
                    {/* 🆕 Bouton Continuer */}
                    <button
                      onClick={() => continueSession(selectedSession.session_id)}
                      className="btn-primary text-sm flex items-center gap-2"
                    >
                      <MessageCircle size={14} />
                      Continuer
                    </button>
                    <button
                      onClick={() => clearSession(selectedSession.session_id)}
                      className="btn-secondary text-sm flex items-center gap-2"
                    >
                      <Trash2 size={14} />
                      Effacer
                    </button>
                  </div>
                </div>

                <div className="space-y-4 max-h-[500px] overflow-y-auto">
                  {messages.map((msg) => (
                    <div
                      key={msg.id}
                      className={`flex gap-3 ${
                        msg.role === 'user' ? 'flex-row-reverse' : ''
                      }`}
                    >
                      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
                        msg.role === 'user' 
                          ? 'bg-dark-100 border border-orange-500' 
                          : 'bg-orange-500'
                      }`}>
                        {msg.role === 'user' 
                          ? <User size={16} className="text-white" />
                          : <Bot size={16} className="text-white" />
                        }
                      </div>
                      <div className={`max-w-[80%] ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                        <div className={`p-3 rounded-2xl ${
                          msg.role === 'user'
                            ? 'bg-orange-500 rounded-tr-none text-white'
                            : 'bg-dark-300 border border-dark-100 rounded-tl-none text-light-100'
                        }`}>
                          <p className="text-sm whitespace-pre-wrap">{msg.content}</p>
                        </div>
                        <p className="text-xs text-light-400 mt-1">
                          {new Date(msg.created_at).toLocaleTimeString()}
                          {msg.latency_ms && ` • ${Math.round(msg.latency_ms)}ms`}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <div className="flex flex-col items-center justify-center py-16">
                <Eye size={48} className="text-light-400 mb-4" />
                <p className="text-light-400">
                  Sélectionnez une conversation pour voir les messages
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ChatHistory;