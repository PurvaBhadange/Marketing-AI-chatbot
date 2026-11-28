import React, { useState, useEffect, useRef } from 'react';
import ChatHeader from './components/ChatHeader';
import MessageBubble from './components/MessageBubble';
import ChatInput from './components/ChatInput';

const INITIAL_WELCOME = {
  id: 'welcome-1',
  sender: 'assistant',
  content: "Hello! I am your AI assistant for Smart Cookie and Continuous Job Network (CJN).\n\n• Smart Cookie: Learn how students earn reward points, teacher recognition coupons, and badges.\n• CJN: Explore 24x7 video job shows, AI Resume Lab, live interview prep, and hiring channels.\n\nAsk me any question or choose one of the suggested prompts below to get started!",
  product: 'both',
  confidence: 1.0,
  sources: ['Smart Cookie & CJN Official Documentation'],
};

export default function App() {
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([INITIAL_WELCOME]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const messagesEndRef = useRef(null);

  // Initialize session on mount
  useEffect(() => {
    async function initSession() {
      try {
        const stored = localStorage.getItem('cjn_sc_chat_session_id');
        if (stored) {
          setSessionId(stored);
          return;
        }
        const res = await fetch('/api/session', { method: 'POST' });
        if (res.ok) {
          const data = await res.json();
          setSessionId(data.session_id);
          localStorage.setItem('cjn_sc_chat_session_id', data.session_id);
        }
      } catch (err) {
        console.warn('Could not initialize session on backend:', err);
        // Fallback local UUID
        const fallback = 'sess_' + Math.random().toString(36).substring(2, 12);
        setSessionId(fallback);
      }
    }
    initSession();
  }, []);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading]);

  const handleResetSession = async () => {
    localStorage.removeItem('cjn_sc_chat_session_id');
    try {
      const res = await fetch('/api/session', { method: 'POST' });
      if (res.ok) {
        const data = await res.json();
        setSessionId(data.session_id);
        localStorage.setItem('cjn_sc_chat_session_id', data.session_id);
      }
    } catch {
      setSessionId('sess_' + Math.random().toString(36).substring(2, 12));
    }
    setMessages([INITIAL_WELCOME]);
    setError(null);
  };

  const handleSendMessage = async (text) => {
    if (!text.trim() || loading) return;

    const userMsg = {
      id: 'msg-' + Date.now(),
      sender: 'user',
      content: text,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMsg]);
    setLoading(true);
    setError(null);

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message: text,
        }),
      });

      if (!res.ok) {
        throw new Error(`Server returned HTTP ${res.status}`);
      }

      const data = await res.json();

      const assistantMsg = {
        id: 'msg-resp-' + Date.now(),
        sender: 'assistant',
        content: data.response,
        sources: data.sources || [],
        confidence: data.confidence,
        product: data.product,
        guardrail_triggered: data.guardrail_triggered,
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, assistantMsg]);
    } catch (err) {
      console.error('Chat error:', err);
      setError('Failed to contact backend API. Ensure FastAPI server is running on :8000.');
      const errorMsg = {
        id: 'msg-err-' + Date.now(),
        sender: 'assistant',
        content: "I'm having trouble connecting to the local backend server right now. Please verify that the backend is running at http://localhost:8000.",
        product: 'unknown',
        confidence: 0,
        sources: [],
      };
      setMessages((prev) => [...prev, errorMsg]);
    } finally {
      setLoading(false);
    }
  };

  const handleFeedback = async (messageId, rating) => {
    try {
      await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message_id: messageId,
          rating: rating,
        }),
      });
    } catch (err) {
      console.warn('Feedback submission failed:', err);
    }
  };

  return (
    <div className="flex flex-col h-screen max-w-4xl mx-auto bg-slate-50 shadow-xl border-x border-slate-200">
      <ChatHeader sessionId={sessionId} onResetSession={handleResetSession} />

      {error && (
        <div className="bg-rose-50 border-b border-rose-200 text-rose-700 px-4 py-2 text-xs font-medium flex items-center justify-between">
          <span>{error}</span>
          <button onClick={() => setError(null)} className="underline hover:no-underline">Dismiss</button>
        </div>
      )}

      {/* Messages Scroll Area */}
      <main className="flex-1 overflow-y-auto p-4 sm:p-6">
        {messages.map((msg) => (
          <MessageBubble key={msg.id} message={msg} onFeedback={handleFeedback} />
        ))}

        {loading && (
          <div className="flex justify-start mb-4">
            <div className="bg-white border border-slate-200 px-4 py-3 rounded-2xl rounded-tl-sm text-sm text-slate-500 shadow-sm flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-slate-400 animate-bounce"></span>
              <span className="w-2 h-2 rounded-full bg-slate-400 animate-bounce [animation-delay:0.2s]"></span>
              <span className="w-2 h-2 rounded-full bg-slate-400 animate-bounce [animation-delay:0.4s]"></span>
              <span className="text-xs text-slate-400 ml-1">Searching product docs & synthesizing answer...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </main>

      <ChatInput onSendMessage={handleSendMessage} disabled={loading} />
    </div>
  );
}