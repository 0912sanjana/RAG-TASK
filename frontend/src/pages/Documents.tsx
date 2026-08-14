import { useEffect, useState } from 'react';
import { Upload, File, Trash2, FileText } from 'lucide-react';
import api from '../services/api';

export default function Documents() {
  const [documents, setDocuments] = useState<any[]>([]);
  const [uploading, setUploading] = useState(false);
  const [dragActive, setDragActive] = useState(false);

  const fetchDocs = () => {
    api.get('/documents/').then(res => setDocuments(res.data)).catch(console.error);
  };

  useEffect(() => {
    fetchDocs();
    const interval = setInterval(fetchDocs, 3000);
    return () => clearInterval(interval);
  }, []);

  const handleUpload = async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    setUploading(true);
    try {
      await api.post('/documents/upload', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      fetchDocs();
    } catch (err) {
      console.error(err);
    } finally {
      setUploading(false);
    }
  };

  const onDrop = (e: any) => {
    e.preventDefault();
    setDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleUpload(e.dataTransfer.files[0]);
    }
  };

  const getStatusColor = (status: string) => {
    if (status === 'INDEXED') return 'text-primary bg-primary/10';
    if (status === 'FAILED') return 'text-red-400 bg-red-400/10';
    return 'text-yellow-400 bg-yellow-400/10';
  };

  return (
    <div className="space-y-6">
      <header className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-text">Documents</h1>
          <p className="text-muted mt-1">Manage your securely uploaded files.</p>
        </div>
      </header>

      <div
        onDragOver={(e) => { e.preventDefault(); setDragActive(true); }}
        onDragLeave={() => setDragActive(false)}
        onDrop={onDrop}
        className={`border-2 border-dashed rounded-xl p-12 flex flex-col items-center justify-center transition-colors ${
          dragActive ? 'border-primary bg-primary/5' : 'border-border bg-secondary'
        }`}
      >
        <Upload className={`w-12 h-12 mb-4 ${dragActive ? 'text-primary' : 'text-muted'}`} />
        <p className="text-lg font-medium text-text mb-2">Drag & drop your files here</p>
        <p className="text-sm text-muted mb-6">Supports PDF, DOCX, TXT</p>
        <label className="cursor-pointer bg-primary hover:bg-primary-dark text-background font-semibold py-2 px-6 rounded-lg transition-colors">
          Browse Files
          <input
            type="file"
            className="hidden"
            accept=".pdf,.docx,.doc,.txt"
            onChange={(e) => {
              if (e.target.files?.[0]) handleUpload(e.target.files[0]);
            }}
          />
        </label>
      </div>

      <div className="bg-secondary border border-border rounded-xl overflow-hidden">
        <table className="w-full text-left">
          <thead className="bg-card/50 border-b border-border">
            <tr>
              <th className="p-4 text-sm font-medium text-muted">Document Name</th>
              <th className="p-4 text-sm font-medium text-muted">Type</th>
              <th className="p-4 text-sm font-medium text-muted">Size</th>
              <th className="p-4 text-sm font-medium text-muted">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border">
            {documents.map((doc) => (
              <tr key={doc.id} className="hover:bg-card/30 transition-colors">
                <td className="p-4 flex items-center gap-3 text-text">
                  <FileText className="w-5 h-5 text-muted" />
                  {doc.filename}
                </td>
                <td className="p-4 text-muted uppercase">{doc.file_type}</td>
                <td className="p-4 text-muted">{(doc.file_size / 1024).toFixed(1)} KB</td>
                <td className="p-4">
                  <span className={`px-2.5 py-1 rounded-full text-xs font-semibold ${getStatusColor(doc.status)}`}>
                    {doc.status.replace('_', ' ')}
                  </span>
                </td>
              </tr>
            ))}
            {documents.length === 0 && (
              <tr>
                <td colSpan={4} className="p-8 text-center text-muted">
                  No documents uploaded yet.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
