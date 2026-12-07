import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/layout/Layout';
import Dashboard from './pages/Dashboard';
import Devices from './pages/Devices';
import Diagnostics from './pages/Diagnostics';
import Alerts from './pages/Alerts';
import Chat from './pages/Chat';
import Monitoring from './pages/Monitoring';
import Topology from './pages/Topology';
import NetworkConfig from './pages/NetworkConfig';
import Notifications from './pages/Notifications';
import ChatHistory from './pages/ChatHistory';



function App() {
  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/devices" element={<Devices />} />
          <Route path="/diagnostics" element={<Diagnostics />} />
          <Route path="/alerts" element={<Alerts />} />
          <Route path="/chat" element={<Chat />} />
          <Route path="/monitoring" element={<Monitoring />} />
	        <Route path="/topology" element={<Topology />} />
          <Route path="/config" element={<NetworkConfig />} />
          <Route path="/notifications" element={<Notifications />} />
          <Route path="/chat-history" element={<ChatHistory />} />



          
          

        </Routes>
      </Layout>
    </Router>
  );
}

export default App;