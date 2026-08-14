import { useEffect, useState } from 'react';
import { ShieldCheck, FileText, MessageSquare, Database } from 'lucide-react';
import api from '../services/api';

export default function Dashboard() {
  const [user, setUser] = useState<any>(null);
  const [docCount, setDocCount] = useState(0);

  useEffect(() => {
    api.get('/auth/me').then(res => setUser(res.data)).catch(console.error);
    api.get('/documents/').then(res => setDocCount(res.data.length)).catch(console.error);
  }, []);

  return (
    <div className="space-y-6">
      <header className="mb-8">
        <h1 className="text-3xl font-bold text-text">Dashboard</h1>
        <p className="text-muted mt-1">Welcome back, {user?.name || 'User'}</p>
      </header>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="bg-secondary border border-border rounded-xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-text">Total Documents</h3>
            <div className="p-2 bg-primary/10 rounded-lg text-primary">
              <FileText className="w-6 h-6" />
            </div>
          </div>
          <p className="text-3xl font-bold text-text">{docCount}</p>
        </div>

        <div className="bg-secondary border border-border rounded-xl p-6">
          <div className="flex items-center justify-between mb-4">
            <h3 className="text-lg font-medium text-text">Tenant ID</h3>
            <div className="p-2 bg-primary/10 rounded-lg text-primary">
              <Database className="w-6 h-6" />
            </div>
          </div>
          <p className="text-sm font-mono text-muted truncate">{user?.tenant_id || '...'}</p>
        </div>
      </div>

      <div className="mt-8">
        <h2 className="text-xl font-bold text-text mb-4">SECURITY STATUS</h2>
        <div className="bg-card border border-border rounded-xl p-6">
          <ul className="space-y-4">
            {[
              'Tenant Isolation Active',
              'PII Masking Active',
              'JWT Authentication Active',
              'Encrypted Password Storage',
              'RAG Source Verification',
              'Prompt Injection Protection'
            ].map((status, idx) => (
              <li key={idx} className="flex items-center gap-3 text-text">
                <ShieldCheck className="w-5 h-5 text-primary" />
                {status}
              </li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
