import React from 'react';
import { Shield } from 'lucide-react';
import { StatusBadge } from './StatusBadge';

export function Header({ backendStatus }) {
  return (
    <header className="header">
      <div className="header-brand">
        <div className="brand-icon">
          <Shield size={22} color="#3b82f6" />
        </div>
        <div className="brand-text">
          <div className="brand-title">TRAPSENSE</div>
          <div className="brand-subtitle">Adaptive Cyber Deception System</div>
        </div>
      </div>
      <div className="header-status">
        <span className="status-label">Backend API:</span>
        <StatusBadge status={backendStatus} />
      </div>
    </header>
  );
}
