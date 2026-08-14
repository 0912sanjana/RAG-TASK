import { useState, useRef, useEffect } from 'react';
import { Send, User, Bot, FileText, ChevronRight, Plus, MessageSquare } from 'lucide-react';
import api from '../services/api';

interface Source {
  document_id: string;
  document_name: string;
  chunk_id: string;
}

interface Message {
  role: 'user' | 'assistant';
  content: string;
  sources?: Source[];
}

interface ChatSession {
  session_id: string;
  title: string;
}

export default function Chat() {
  const [sessions, setSessions] = useState<ChatSession[]>([]);
  const [currentSessionId, setCurrentSessionId] = useState<string>(crypto.randomUUID());
  
  const defaultMessages: Message[] = [
    { role: 'assistant', content: 'Hello! I am SecureRAG. You can ask me questions about your uploaded documents.' }
  ];
  const [messages, setMessages] = useState<Message[]>(defaultMessages);
  
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const fetchSessions = async () => {
    try {
      const res = await api.get('/chat/sessions');
      setSessions(res.data);
    } catch (err) {
      console.error("Failed to load sessions", err);
    }
  };

  useEffect(() => {
    fetchSessions();
  }, []);

  useEffect(() => {
    const fetchHistory = async () => {
      try {
        const res = await api.get(`/chat/history?session_id=${currentSessionId}`);
        if (res.data && res.data.length > 0) {
          const historyMessages: Message[] = [];
          res.data.forEach((q: any) => {
            historyMessages.push({ role: 'user', content: q.query });
            historyMessages.push({ role: 'assistant', content: q.answer });
          });
          setMessages([...defaultMessages, ...historyMessages]);
        } else {
          setMessages(defaultMessages);
        }
      } catch (err) {
        console.error("Failed to load chat history", err);
      }
    };
    fetchHistory();
  }, [currentSessionId]);

  const handleNewChat = () => {
    setCurrentSessionId(crypto.randomUUID());
    setMessages(defaultMessages);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userQuery = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userQuery }]);
    setLoading(true);

    try {
      const res = await api.post('/chat/query', { 
        query: userQuery,
        session_id: currentSessionId
      });
      setMessages(prev => [...prev, { 
        role: 'assistant', 
        content: res.data.answer,
        sources: res.data.sources
      }]);
      // Refresh sessions to show the new one
      fetchSessions();
    } catch (err) {
      setMessages(prev => [...prev, { role: 'assistant', content: 'Error: Could not generate response from the LLM.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex flex-col h-[calc(100vh-4rem)]">
      <header className="mb-6">
        <h1 className="text-3xl font-bold text-text">Ask AI</h1>
        <p className="text-muted mt-1">Chat securely with your documents.</p>
      </header>

      <div className="flex-1 bg-secondary border border-border rounded-xl flex overflow-hidden">
        {/* Sidebar */}
        <div className="w-64 bg-card border-r border-border flex flex-col shrink-0">
          <div className="p-4 border-b border-border">
            <button 
              onClick={handleNewChat}
              className="w-full flex items-center justify-center gap-2 bg-primary hover:bg-primary-dark text-background py-2 px-4 rounded-lg transition-colors font-medium"
            >
              <Plus className="w-4 h-4" /> New Chat
            </button>
          </div>
          <div className="flex-1 overflow-y-auto p-3 space-y-2">
            <h3 className="text-xs font-semibold text-muted uppercase tracking-wider mb-3 px-2">Recent Chats</h3>
            {sessions.map((session) => (
              <button
                key={session.session_id}
                onClick={() => setCurrentSessionId(session.session_id)}
                className={`w-full text-left px-3 py-2 rounded-lg text-sm flex items-center gap-2 truncate transition-colors ${
                  currentSessionId === session.session_id 
                    ? 'bg-secondary text-primary font-medium' 
                    : 'text-text hover:bg-secondary/50'
                }`}
              >
                <MessageSquare className="w-4 h-4 shrink-0" />
                <span className="truncate">{session.title}</span>
              </button>
            ))}
            {sessions.length === 0 && (
              <p className="text-sm text-muted text-center italic mt-4">No past chats.</p>
            )}
          </div>
        </div>

        {/* Chat Area */}
        <div className="flex-1 flex flex-col overflow-hidden">
          <div className="flex-1 overflow-y-auto p-6 space-y-6">
            {messages.map((msg, i) => (
              <div key={i} className={`flex gap-4 max-w-3xl ${msg.role === 'user' ? 'ml-auto' : ''}`}>
                <div className={`w-8 h-8 rounded-full flex items-center justify-center shrink-0 ${
                  msg.role === 'user' ? 'bg-primary text-background' : 'bg-card border border-border text-primary'
                }`}>
                  {msg.role === 'user' ? <User className="w-5 h-5" /> : <Bot className="w-5 h-5" />}
                </div>
                <div className={`flex flex-col gap-2 ${msg.role === 'user' ? 'items-end' : ''}`}>
                  <div className={`p-4 rounded-2xl ${
                    msg.role === 'user' 
                      ? 'bg-primary text-background rounded-tr-none' 
                      : 'bg-card border border-border text-text rounded-tl-none'
                  }`}>
                    <p className="whitespace-pre-wrap">{msg.content}</p>
                  </div>
                  
                  {msg.sources && msg.sources.length > 0 && (
                    <div className="mt-2 space-y-2 w-full">
                      <p className="text-xs font-semibold text-muted uppercase tracking-wider flex items-center gap-1">
                        <FileText className="w-3 h-3" /> Sources
                      </p>
                      <div className="flex flex-wrap gap-2">
                        {msg.sources.map((s, idx) => (
                          <div key={idx} className="flex items-center gap-1 text-xs bg-card border border-border px-2 py-1 rounded-md text-muted">
                            <ChevronRight className="w-3 h-3 text-primary" />
                            {s.document_name}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              </div>
            ))}
            {loading && (
              <div className="flex gap-4">
                <div className="w-8 h-8 rounded-full bg-card border border-border text-primary flex items-center justify-center shrink-0">
                  <Bot className="w-5 h-5" />
                </div>
                <div className="p-4 rounded-2xl bg-card border border-border text-text rounded-tl-none flex gap-1">
                  <div className="w-2 h-2 rounded-full bg-primary/50 animate-bounce"></div>
                  <div className="w-2 h-2 rounded-full bg-primary/50 animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                  <div className="w-2 h-2 rounded-full bg-primary/50 animate-bounce" style={{ animationDelay: '0.4s' }}></div>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>

          <div className="p-4 bg-card border-t border-border">
            <form onSubmit={handleSubmit} className="relative max-w-3xl mx-auto flex items-center">
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask a question about your documents... (e.g. 'What is the contract duration?')"
                className="w-full bg-secondary border border-border rounded-full pl-6 pr-14 py-3.5 text-text focus:outline-none focus:border-primary focus:ring-1 focus:ring-primary transition-all"
              />
              <button
                type="submit"
                disabled={!input.trim() || loading}
                className="absolute right-2 p-2 bg-primary hover:bg-primary-dark text-background rounded-full transition-colors disabled:opacity-50"
              >
                <Send className="w-5 h-5" />
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
