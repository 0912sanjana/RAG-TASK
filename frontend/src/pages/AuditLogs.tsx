import { useEffect, useState } from 'react';
import { Activity } from 'lucide-react';
import api from '../services/api';

export default function AuditLogs() {
  const [logs, setLogs] = useState<any[]>([]);

  useEffect(() => {
    api.get('/audit/').then(res => setLogs(res.data)).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <header className="mb-8">
        <h1 className="text-3xl font-bold text-text">Audit Logs</h1>
        <p className="text-muted mt-1">Review activity for your tenant.</p>
      </header>

      <div className="bg-secondary border border-border rounded-xl overflow-hidden">
        <table className="w-full text-left">
          <thead className="bg-card/50 border-b border-border">
            <tr>
              <th className="p-4 text-sm font-medium text-muted">Timestamp</th>
              <th className="p-4 text-sm font-medium text-muted">Action</th>
              <th className="p-4 text-sm font-medium text-muted">Resource</th>
              <th className="p-4 text-sm font-medium text-muted">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {logs.map((log) => (
              <tr key={log.id} className="hover:bg-card/30 transition-colors">
                <td className="p-4 text-text text-sm whitespace-nowrap">
                  {new Date(log.timestamp).toLocaleString()}
                </td>
                <td className="p-4 flex items-center gap-3 text-text">
                  <Activity className="w-4 h-4 text-muted" />
                  {log.action}
                </td>
                <td className="p-4 text-muted text-sm">{log.resource_id || '-'}</td>
                <td className="p-4">
                  <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${
                    log.status === 'SUCCESS' ? 'text-primary bg-primary/10' : 'text-red-400 bg-red-400/10'
                  }`}>
                    {log.status}
                  </span>
                </td>
              </tr>
            ))}
            {logs.length === 0 && (
              <tr>
                <td colSpan={4} className="p-8 text-center text-muted">
                  No audit logs available.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
