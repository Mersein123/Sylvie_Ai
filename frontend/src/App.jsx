import React, { lazy, Suspense } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Layout from './components/layout/Layout';
import RequireAuth from './auth/RequireAuth';
import { AuthProvider } from './auth/AuthContext';

const Dashboard = lazy(() => import('./pages/Dashboard'));
const Devices = lazy(() => import('./pages/Devices'));
const Diagnostics = lazy(() => import('./pages/Diagnostics'));
const Alerts = lazy(() => import('./pages/Alerts'));
const Chat = lazy(() => import('./pages/Chat'));
const Monitoring = lazy(() => import('./pages/Monitoring'));
const Topology = lazy(() => import('./pages/Topology'));
const NetworkConfig = lazy(() => import('./pages/NetworkConfig'));
const Notifications = lazy(() => import('./pages/Notifications'));
const ChatHistory = lazy(() => import('./pages/ChatHistory'));
const Login = lazy(() => import('./pages/Login'));
const AcceptInvitation = lazy(() => import('./pages/AcceptInvitation'));
const UserManagement = lazy(() => import('./pages/UserManagement'));

function App() {
  return (
    <AuthProvider>
    <Router>
      <Suspense fallback={<div role="status">Chargement...</div>}>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/invite" element={<AcceptInvitation />} />
        <Route element={<RequireAuth />}>
          <Route element={<Layout />}>
            <Route path="/" element={<Dashboard />} />
            <Route path="/devices" element={<Devices />} />
            <Route path="/diagnostics" element={<Diagnostics />} />
            <Route path="/alerts" element={<Alerts />} />
            <Route path="/chat" element={<Chat />} />
            <Route path="/monitoring" element={<Monitoring />} />
            <Route path="/topology" element={<Topology />} />
            <Route path="/config" element={<NetworkConfig />} />
            <Route path="/chat-history" element={<ChatHistory />} />
            <Route element={<RequireAuth roles={['admin']} />}>
              <Route path="/users" element={<UserManagement />} />
              <Route path="/notifications" element={<Notifications />} />
            </Route>
          </Route>
        </Route>
      </Routes>
      </Suspense>
    </Router>
    </AuthProvider>
  );
}

export default App;