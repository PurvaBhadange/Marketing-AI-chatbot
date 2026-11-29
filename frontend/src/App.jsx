import React, { useState, useEffect, useRef } from 'react';
import ChatHeader from './components/ChatHeader';
import MessageBubble from './components/MessageBubble';
import ChatInput from './components/ChatInput';
import AssessmentModal from './components/AssessmentModal';
import ShareCardModal from './components/ShareCardModal';
import LeadModal from './components/LeadModal';

const DEFAULT_WELCOME = {
  id: 'welcome-init',
  sender: 'assistant',
  content: "Hi! I am the AI assistant for Continuous Job Network (CJN) and Smart Cookie. Whether you're preparing for campus placements, want recognition for your achievements, or represent an educational institution, I'm here to help you take the next step.",
  product: 'both',
  confidence: 1.0,
  sources: ['https://cjnnow.com/', 'https://smartcookie.in/'],
  buttons: [
    { id: 'btn_job', label: 'Get a job or internship', path: 'job' },
    { id: 'btn_rec', label: 'Get recognised for my achievements', path: 'recognition' },
    { id: 'btn_tch', label: "I'm a teacher or college", path: 'teacher' },
    { id: 'btn_exp', label: 'Just exploring (30s tour)', path: 'exploring' }
  ]
};

export default function App() {
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([DEFAULT_WELCOME]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Modals state
  const [isAssessmentOpen, setIsAssessmentOpen] = useState(false);
  const [isShareCardOpen, setIsShareCardOpen] = useState(false);
  const [isLeadModalOpen, setIsLeadModalOpen] = useState(false);
  const [leadDefaultPath, setLeadDefaultPath] = useState('job');
  const [cardScore, setCardScore] = useState(85);

  const messagesEndRef = useRef(null);

  // Initialize session on mount
  useEffect(() => {
    async function initSession() {
      try {
        const stored = localStorage.getItem('cjn_sc_chat_session_id');
        const res = await fetch('/api/session', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ persona: 'student' })
        });

        if (res.ok) {
          const data = await res.json();
          setSessionId(data.session_id);
          localStorage.setItem('cjn_sc_chat_session_id', data.session_id);

          if (data.opening_message) {
            setMessages([
              {
                id: 'welcome-' + data.session_id,
                sender: 'assistant',
                content: data.opening_message,
                product: 'both',
                confidence: 1.0,
                sources: ['Company Materials: CJN & Smart Cookie Write-ups'],
                buttons: data.initial_buttons || DEFAULT_WELCOME.buttons
              }
            ]);
          }
        } else if (stored) {
          setSessionId(stored);
        }
      } catch (err) {
        console.warn('Backend session init fallback:', err);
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
      const res = await fetch('/api/session', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ persona: 'student' })
      });
      if (res.ok) {
        const data = await res.json();
        setSessionId(data.session_id);
        localStorage.setItem('cjn_sc_chat_session_id', data.session_id);
        setMessages([
          {
            id: 'welcome-' + data.session_id,
            sender: 'assistant',
            content: data.opening_message || DEFAULT_WELCOME.content,
            product: 'both',
            confidence: 1.0,
            sources: ['Company Materials: CJN & Smart Cookie Write-ups'],
            buttons: data.initial_buttons || DEFAULT_WELCOME.buttons
          }
        ]);
      }
    } catch {
      setSessionId('sess_' + Math.random().toString(36).substring(2, 12));
      setMessages([DEFAULT_WELCOME]);
    }
    setError(null);
  };

  const handleSendMessage = async (text) => {
    if (!text.trim() || loading) return;

    const userMsg = {
      id: 'msg-' + Date.now(),
      sender: 'user',
      content: text,
      timestamp: new Date().toISOString()
    };

    const asstMsgId = 'msg-resp-' + Date.now();
    const assistantPlaceholder = {
      id: asstMsgId,
      sender: 'assistant',
      content: '',
      sources: [],
      confidence: 1.0,
      timestamp: new Date().toISOString()
    };

    setMessages((prev) => [...prev, userMsg, assistantPlaceholder]);
    setLoading(true);
    setError(null);

    try {
      const res = await fetch('/api/chat/stream', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message: text
        })
      });

      if (!res.ok) {
        // Graceful fallback to synchronous /api/chat
        const fallbackRes = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ session_id: sessionId, message: text })
        });
        if (!fallbackRes.ok) throw new Error(`HTTP ${fallbackRes.status}`);
        const data = await fallbackRes.json();
        setMessages((prev) =>
          prev.map((m) =>
            m.id === asstMsgId
              ? {
                  ...m,
                  content: data.answer,
                  sources: data.sources || [],
                  confidence: data.confidence,
                  bridge: data.bridge,
                  cta: data.cta,
                  cross_sell: data.cross_sell,
                  follow_up_chips: data.follow_up_chips || []
                }
              : m
          )
        );
        return;
      }

      const reader = res.body.getReader();
      const decoder = new TextDecoder();
      let accumulatedText = '';
      let buffer = '';

      while (true) {
        const { value, done } = await reader.read();
        if (done) break;
        buffer += decoder.decode(value, { stream: true });
        const lines = buffer.split('\n');
        buffer = lines.pop();

        for (const line of lines) {
          const trimmed = line.trim();
          if (trimmed.startsWith('data: ')) {
            try {
              const ev = JSON.parse(trimmed.slice(6));
              if (ev.type === 'meta') {
                setMessages((prev) =>
                  prev.map((m) =>
                    m.id === asstMsgId
                      ? {
                          ...m,
                          sources: ev.sources || [],
                          confidence: ev.confidence,
                          bridge: ev.bridge,
                          cta: ev.cta,
                          follow_up_chips: ev.follow_up_chips || []
                        }
                      : m
                  )
                );
              } else if (ev.type === 'token') {
                setLoading(false);
                accumulatedText += ev.token;
                setMessages((prev) =>
                  prev.map((m) =>
                    m.id === asstMsgId ? { ...m, content: accumulatedText } : m
                  )
                );
              } else if (ev.type === 'done') {
                setLoading(false);
                setMessages((prev) =>
                  prev.map((m) =>
                    m.id === asstMsgId ? { ...m, content: ev.full_answer || accumulatedText } : m
                  )
                );
              }
            } catch {
              // Ignore partial JSON chunks
            }
          }
        }
      }
    } catch (err) {
      console.error('Chat error:', err);
      setMessages((prev) =>
        prev.map((m) =>
          m.id === asstMsgId
            ? {
                ...m,
                content: "I'm having trouble connecting to the local backend server. Please verify that the FastAPI server is running at http://127.0.0.1:8000.",
                sources: []
              }
            : m
        )
      );
    } finally {
      setLoading(false);
    }
  };

  const handleActionClick = (btn) => {
    if (btn.path === 'job') {
      setIsAssessmentOpen(true);
    } else if (btn.path === 'teacher') {
      setLeadDefaultPath('teacher');
      setIsLeadModalOpen(true);
    } else if (btn.path === 'recognition') {
      handleSendMessage("Tell me how Smart Cookie reward points and soft rewards work.");
    } else {
      handleSendMessage("Give me a quick 30-second tour of CJN and Smart Cookie.");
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
          rating: rating
        })
      });
    } catch (err) {
      console.warn('Feedback submission failed:', err);
    }
  };

  const handleOpenShareCardFromScore = (score) => {
    setCardScore(score);
    setIsShareCardOpen(true);
  };

  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-100 via-slate-50 to-slate-200/70 flex items-center justify-center sm:p-3 md:p-5 selection:bg-blue-100 font-sans">
      <div className="flex flex-col h-screen sm:h-[92vh] max-w-4xl w-full mx-auto bg-slate-50/70 sm:rounded-2xl shadow-2xl shadow-slate-300/50 border-x sm:border border-slate-200/80 overflow-hidden relative backdrop-blur-sm">
        <ChatHeader
          sessionId={sessionId}
          isGenerating={loading}
          onResetSession={handleResetSession}
          onOpenAssessment={() => setIsAssessmentOpen(true)}
          onOpenLeadModal={() => {
            setLeadDefaultPath('job');
            setIsLeadModalOpen(true);
          }}
        />

      {error && (
        <div className="bg-rose-50 border-b border-rose-200 text-rose-700 px-4 py-2 text-xs font-medium flex items-center justify-between">
          <span>{error}</span>
          <button onClick={() => setError(null)} className="underline hover:no-underline">Dismiss</button>
        </div>
      )}

      {/* Messages Scroll Area */}
      <main className="flex-1 overflow-y-auto p-4 sm:p-6">
        {messages.map((msg) => (
          <MessageBubble
            key={msg.id}
            message={msg}
            onFeedback={handleFeedback}
            onSelectAction={handleActionClick}
            onSendMessage={handleSendMessage}
          />
        ))}

        {loading && !messages.some(m => m.sender === 'assistant' && !m.content) && (
          <div className="flex justify-start mb-4">
            <div className="bg-white border border-slate-200 px-4 py-3 rounded-2xl rounded-tl-sm text-xs text-slate-500 shadow-2xs flex items-center gap-2">
              <span className="w-1.5 h-1.5 rounded-full bg-slate-400 animate-bounce"></span>
              <span className="w-1.5 h-1.5 rounded-full bg-slate-400 animate-bounce [animation-delay:0.2s]"></span>
              <span className="w-1.5 h-1.5 rounded-full bg-slate-400 animate-bounce [animation-delay:0.4s]"></span>
              <span className="text-[11px] text-slate-400 ml-1">Synthesizing answer & matching next step...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </main>

      <ChatInput onSendMessage={handleSendMessage} disabled={loading} />

      {/* Interactive Modals */}
      <AssessmentModal
        sessionId={sessionId}
        isOpen={isAssessmentOpen}
        onClose={() => setIsAssessmentOpen(false)}
        onOpenShareCard={handleOpenShareCardFromScore}
      />

      <ShareCardModal
        sessionId={sessionId}
        defaultScore={cardScore}
        isOpen={isShareCardOpen}
        onClose={() => setIsShareCardOpen(false)}
      />

      <LeadModal
        sessionId={sessionId}
        isOpen={isLeadModalOpen}
        onClose={() => setIsLeadModalOpen(false)}
        defaultPath={leadDefaultPath}
      />
      </div>
    </div>
  );
}
