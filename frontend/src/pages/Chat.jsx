import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader2, Sparkles, Zap, Plus, History } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import api from '../api/client';

const Chat = () => {
  const navigate = useNavigate();
  const [messages, setMessages] = useState([
    {
      id: 1,
      role: 'assistant',
      content: 'Bonjour ! Je suis votre assistant réseau IA. Comment puis-je vous aider ?',
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [sessionId, setSessionId] = useState(null);
  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Charger la session depuis localStorage au démarrage
  useEffect(() => {
    const savedSessionId = localStorage.getItem('chat_session_id');
    if (savedSessionId) {
      loadSession(savedSessionId);
    }
  }, []);

  const loadSession = async (id) => {
    try {
      const response = await api.get(`/api/v1/chat-history/sessions/${id}`);
      const session = response.data.session;
      const sessionMessages = response.data.messages || [];
      
      if (sessionMessages.length > 0) {
        const formattedMessages = sessionMessages.map(msg => ({
          id: msg.id,
          role: msg.role,
          content: msg.content,
          timestamp: new Date(msg.created_at)
        }));
        
        setMessages(formattedMessages);
        setSessionId(id);
      }
    } catch (error) {
      console.error('Erreur chargement session:', error);
      localStorage.removeItem('chat_session_id');
    }
  };

  const startNewSession = () => {
    setSessionId(null);
    localStorage.removeItem('chat_session_id');
    setMessages([
      {
        id: Date.now(),
        role: 'assistant',
        content: 'Nouvelle conversation. Comment puis-je vous aider ?',
        timestamp: new Date()
      }
    ]);
  };

  const handleSend = async () => {
    if (!input.trim() || loading) return;

    const userMessage = {
      id: Date.now(),
      role: 'user',
      content: input,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setLoading(true);

    try {
      const payload = { message: input };
      if (sessionId) {
        payload.session_id = sessionId;
      }

      const response = await api.post('/api/v1/chat/', payload);

      // Sauvegarder le session_id
      if (response.data.session_id) {
        setSessionId(response.data.session_id);
        localStorage.setItem('chat_session_id', response.data.session_id);
      }

      const assistantMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: response.data.response || 'Je n\'ai pas pu générer de réponse.',
        timestamp: new Date()
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Erreur:', error);
      const errorMessage = {
        id: Date.now() + 1,
        role: 'assistant',
        content: '❌ Désolé, une erreur est survenue. Vérifiez que le serveur est en cours d\'exécution.',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const quickQuestions = [
    'Comment détecter une panne réseau ?',
    'Explique-moi les VLAN',
    'Quels sont les outils de diagnostic ?',
    'Sécuriser un réseau d\'entreprise'
  ];

  return (
    <div className="h-[calc(100vh-120px)]">
      <div className="card h-full flex flex-col p-0 overflow-hidden">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-dark-100">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-full bg-orange-500/20 flex items-center justify-center border-2 border-orange-500">
              <Bot size={22} className="text-orange-500" />
            </div>
            <div>
              <h2 className="text-white font-semibold">Assistant IA</h2>
              <div className="flex items-center gap-2">
                <span className="status-dot online"></span>
                <span className="text-xs text-light-400">
                  {sessionId ? `Session: ${sessionId.slice(0, 8)}...` : 'Nouvelle conversation'}
                </span>
              </div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => navigate('/chat-history')}
              className="p-2 rounded-lg hover:bg-dark-100 text-light-400 hover:text-white transition-all"
              title="Voir l'historique"
            >
              <History size={18} />
            </button>
            <button
              onClick={startNewSession}
              className="p-2 rounded-lg hover:bg-dark-100 text-light-400 hover:text-white transition-all"
              title="Nouvelle conversation"
            >
              <Plus size={18} />
            </button>
            <span className="badge-orange flex items-center gap-1">
              <Zap size={12} />
              Llama 3.2
            </span>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-4 space-y-4">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex gap-3 ${msg.role === 'user' ? 'flex-row-reverse' : ''}`}
            >
              <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 
                ${msg.role === 'user' ? 'bg-dark-100 border border-orange-500' : 'bg-orange-500'}`}>
                {msg.role === 'user' ? <User size={16} className="text-white" /> : <Bot size={16} className="text-white" />}
              </div>
              <div className={`max-w-[80%] ${msg.role === 'user' ? 'items-end' : 'items-start'}`}>
                <div className={`p-3 rounded-2xl ${
                  msg.role === 'user' 
                    ? 'bg-orange-500 rounded-tr-none text-white' 
                    : 'bg-dark-300 border border-dark-100 rounded-tl-none text-light-100'
                }`}>
                  <p className="text-sm whitespace-pre-wrap leading-relaxed">{msg.content}</p>
                </div>
                <p className="text-xs text-light-400 mt-1">
                  {msg.timestamp.toLocaleTimeString()}
                </p>
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex gap-3">
              <div className="w-8 h-8 rounded-full bg-orange-500 flex items-center justify-center flex-shrink-0">
                <Bot size={16} className="text-white" />
              </div>
              <div className="bg-dark-300 border border-dark-100 rounded-2xl rounded-tl-none p-3">
                <div className="flex gap-1.5">
                  <span className="w-2 h-2 bg-orange-500 rounded-full animate-typing"></span>
                  <span className="w-2 h-2 bg-orange-500 rounded-full animate-typing" style={{ animationDelay: '0.2s' }}></span>
                  <span className="w-2 h-2 bg-orange-500 rounded-full animate-typing" style={{ animationDelay: '0.4s' }}></span>
                </div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input */}
        <div className="p-4 border-t border-dark-100">
          <div className="flex flex-wrap gap-2 mb-3">
            {quickQuestions.map((q, i) => (
              <button
                key={i}
                onClick={() => { setInput(q); inputRef.current?.focus(); }}
                className="flex items-center gap-1.5 px-3 py-1.5 rounded-full text-xs 
                           bg-dark-300 border border-dark-100 text-light-400 
                           hover:border-orange-500 hover:text-white transition-all"
              >
                <Sparkles size={12} className="text-orange-500" />
                {q}
              </button>
            ))}
          </div>
          <div className="flex gap-3">
            <input
              ref={inputRef}
              type="text"
              className="input-orange flex-1"
              placeholder="Posez votre question réseau..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={loading}
            />
            <button
              className="btn-primary flex items-center gap-2 px-4"
              onClick={handleSend}
              disabled={loading || !input.trim()}
            >
              {loading ? <Loader2 size={18} className="animate-spin" /> : <Send size={18} />}
              <span className="hidden sm:inline">Envoyer</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Chat;