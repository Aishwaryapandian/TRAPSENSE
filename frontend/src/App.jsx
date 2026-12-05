import React, { useState, useEffect } from 'react';
import {
  LayoutDashboard,
  ShieldAlert,
  FileText,
  Activity,
  Award,
  Cpu,
  RefreshCw,
} from 'lucide-react';
import { Header } from './components/common/Header';
import { getBackendHealth } from './api/health';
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

  const checkStatus = async () => {
    setBackendStatus('loading');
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

          <div style={{ marginTop: 'auto', paddingTop: '1rem', borderTop: '1px solid var(--border-color)' }}>
            <button
              className="nav-item"
              onClick={checkStatus}
              title="Re-check backend API connectivity"
            >
              <RefreshCw size={16} />
              <span>Refresh Health</span>
            </button>
          </div>
        </aside>

        <main className="content-area">{renderModule()}</main>
      </div>

      <footer className="footer">
        TRAPSENSE &mdash; Adaptive Cyber Deception with Attacker Behavior & Effectiveness Scoring
      </footer>
    </div>
  );
}
