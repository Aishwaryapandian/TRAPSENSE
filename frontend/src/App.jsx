
import React, { useState, useEffect } from 'react';
import {
  LayoutDashboard,
  ShieldAlert,
  FileText,
  Activity,
  Award,
  Cpu,
  RefreshCw,
  LogOut,
} from 'lucide-react';

import { Header } from './components/common/Header';
import { Login } from './components/common/Login';
import { getBackendHealth } from './api/health';
import { checkAdminSession, logoutAdmin } from './api/auth';

import { MonitoringDashboard } from './modules/dashboard';
import { DecoysModule } from './modules/decoys';
import { LogsModule } from './modules/logs';
import { AnalysisModule } from './modules/analysis';
import { ScoringModule } from './modules/scoring';
import { AdaptiveModule } from './modules/adaptive';

import './App.css';

export default function App() {
  const [activeTab, setActiveTab] = useState('dashboard');
  const [backendStatus, setBackendStatus] = useState('loading');
  const [backendInfo, setBackendInfo] = useState(null);
  const [admin, setAdmin] = useState(null);
  const [authLoading, setAuthLoading] = useState(true);
  const [logoutLoading, setLogoutLoading] = useState(false);

  const checkStatus = async () => {
    try {
      const data = await getBackendHealth();
      setBackendStatus(data.status === 'ok' ? 'online' : 'error');
      setBackendInfo(data);
    } catch {
      setBackendStatus('error');
      setBackendInfo(null);
    }
  };

  useEffect(() => {
    checkStatus();

    const interval = setInterval(checkStatus, 30000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    let active = true;

    checkAdminSession()
      .then((data) => {
        if (active) setAdmin(data.username);
      })
      .catch(() => {
        if (active) setAdmin(null);
      })
      .finally(() => {
        if (active) setAuthLoading(false);
      });

    return () => {
      active = false;
    };
  }, []);

  const handleLogin = (username) => {
    setAdmin(username);
    setActiveTab('dashboard');
  };

  const handleLogout = async () => {
    setLogoutLoading(true);

    try {
      await logoutAdmin();
    } catch (error) {
      console.error('Logout request failed:', error);
    } finally {
      setAdmin(null);
      setActiveTab('dashboard');
      setLogoutLoading(false);
    }
  };

  const renderModule = () => {
    switch (activeTab) {
      case 'dashboard':
        return <MonitoringDashboard backendInfo={backendInfo} />;
      case 'decoys':
        return <DecoysModule />;
      case 'logs':
        return <LogsModule />;
      case 'analysis':
        return <AnalysisModule />;
      case 'scoring':
        return <ScoringModule />;
      case 'adaptive':
        return <AdaptiveModule />;
      default:
        return <MonitoringDashboard backendInfo={backendInfo} />;
    }
  };

  const navItems = [
    { id: 'dashboard', label: 'Monitoring Dashboard', icon: LayoutDashboard },
    { id: 'decoys', label: 'Decoy Services', icon: ShieldAlert },
    { id: 'logs', label: 'Activity Logging', icon: FileText },
    { id: 'analysis', label: 'Behavior Analysis', icon: Activity },
    { id: 'scoring', label: 'Effectiveness Scoring', icon: Award },
    { id: 'adaptive', label: 'Adaptive Deception', icon: Cpu },
  ];

  if (authLoading) {
    return <div className="auth-loading">Checking admin session...</div>;
  }

  if (!admin) {
    return <Login onLogin={handleLogin} />;
  }

  return (
    <div className="app-layout">
      <Header backendStatus={backendStatus} />

      <div className="main-body">
        <aside className="sidebar">
          <div className="nav-section-title">Deception System</div>

          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = activeTab === item.id;

            return (
              <button
                key={item.id}
                className={`nav-item ${isActive ? 'active' : ''}`}
                onClick={() => setActiveTab(item.id)}
              >
                <Icon size={18} />
                <span>{item.label}</span>
              </button>
            );
          })}

          <div className="sidebar-account">
            <span>Logged in as: {admin}</span>

            <button
              className="nav-item"
              onClick={checkStatus}
              title="Refresh backend connection"
            >
              <RefreshCw size={16} />
              <span>Refresh Health</span>
            </button>

            <button
              className="nav-item logout-item"
              onClick={handleLogout}
              disabled={logoutLoading}
            >
              <LogOut size={16} />
              <span>{logoutLoading ? 'Signing out...' : 'Logout'}</span>
            </button>
          </div>
        </aside>

        <main className="content-area">{renderModule()}</main>
      </div>

      <footer className="footer">
        TRAPSENSE — Adaptive Cyber Deception with Attacker Behavior & Effectiveness Scoring
      </footer>
    </div>
  );
}
