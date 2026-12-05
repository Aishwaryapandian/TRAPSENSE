import React from 'react';

export function StatusBadge({ status }) {
  const getBadgeStyle = () => {
    switch (status) {
      case 'online':
      case 'ok':
        return {
          bg: 'rgba(16, 185, 129, 0.15)',
          color: '#34d399',
          border: '1px solid rgba(16, 185, 129, 0.3)',
          label: 'ONLINE',
        };
      case 'loading':
        return {
          bg: 'rgba(59, 130, 246, 0.15)',
          color: '#60a5fa',
          border: '1px solid rgba(59, 130, 246, 0.3)',
          label: 'CHECKING',
        };
      case 'error':
      default:
        return {
          bg: 'rgba(239, 68, 68, 0.15)',
          color: '#f87171',
          border: '1px solid rgba(239, 68, 68, 0.3)',
          label: 'OFFLINE',
        };
    }
  };

  const badge = getBadgeStyle();

  return (
    <span
      style={{
        display: 'inline-flex',
        alignItems: 'center',
        gap: '6px',
        padding: '3px 10px',
        borderRadius: '9999px',
        fontSize: '0.75rem',
        fontWeight: 600,
        letterSpacing: '0.05em',
        backgroundColor: badge.bg,
        color: badge.color,
        border: badge.border,
      }}
    >
      <span
        style={{
          width: '6px',
          height: '6px',
          borderRadius: '50%',
          backgroundColor: badge.color,
        }}
      />
      {badge.label}
    </span>
  );
}
