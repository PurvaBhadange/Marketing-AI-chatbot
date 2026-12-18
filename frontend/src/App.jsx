import { LanguageBar, useLanguage, paths } from './Language'
import React, { useState, useEffect, useRef } from 'react';
import ChatHeader from './components/ChatHeader';
import MessageBubble from './components/MessageBubble';
import ChatInput from './components/ChatInput';
import AssessmentModal from './components/AssessmentModal';
import ShareCardModal from './components/ShareCardModal';
import LeadModal from './components/LeadModal';

const PATH_INTROS = {
  candidate: {
    content: [
      'CJN helps you prepare, get seen in live shows, and handle job offers with confidence.',
      'What you can do on CJN:',
      '- Build job readiness through shows for aptitude, interviews and technical preparation.',
      '- Present your work in Talent Parade, Project Showcase, and your AI video resume.',
      '- Pitch live to employers in Shark Tank for Placement and review offers in Offer Room.'
    ].join('\n'),
    bridge: 'Open the candidate portal on cjnnow.com or pick a question below to explore further.',
    cta: { id: 'candidate_signup', label: 'Join as a candidate', url: '/r/candidate_signup?variant=A&path=candidate' },
    answer_id: 'cand_prepare_jobs',
    follow_up_chips: [
      'How can CJN help me prepare for jobs?',
      'What is Shark Tank for Placement?',
      'What is the AI Interview and how much does it cost?'
    ]
  },
  college: {
    content: [
      'CJN puts your campus, departments and placement drives on air in front of hiring employers.',
      'What colleges get on CJN:',
      '- Present labs, departments and student batches in a College Infomercial.',
      '- Highlight placement preparation and TPO efforts in the TPO Showcase.',
      '- Upload custom campus shows, organize student data, and run campus drives.'
    ].join('\n'),
    bridge: 'Connect with the CJN campus team to plan your College Infomercial and TPO Showcase.',
    cta: { id: 'college_enquiry', label: 'Ask the CJN team', action_type: 'lead_modal', lead_type: 'college', url: '/r/college_enquiry?variant=A&path=college' },
    answer_id: 'col_placements',
    follow_up_chips: [
      'How will CJN help our college placements?',
      'What is a College Infomercial?',
      'How do campus drives work on CJN?'
    ]
  },
  employer: {
    content: [
      'CJN lets hiring teams present roles on video and judge candidates before scheduling interviews.',
      'How employers hire on CJN:',
      '- Share company culture and teams through a Company Infomercial.',
      '- Turn job descriptions into CJN video broadcasts with a scan-to-apply QR code.',
      '- Review student video resumes and proctored group discussion reports from your office.'
    ].join('\n'),
    bridge: 'Talk to the CJN hiring team to launch CJN job videos and live student evaluations.',
    cta: { id: 'employer_enquiry', label: 'Ask the CJN team', action_type: 'lead_modal', lead_type: 'employer', url: '/r/employer_enquiry?variant=A&path=employer' },
    answer_id: 'emp_reach_students',
    follow_up_chips: [
      'How can an employer reach students on CJN?',
      'What does an employer learn from a CJN group discussion?',
      'Can employers watch student video resumes on CJN?'
    ]
  },
  exploring: {
    content: [
      'CJN is a 24x7 TV and streaming channel where every step of hiring runs as interactive video shows.',
      'How the network works:',
      '- Live shows serve candidates, colleges and employers under one channel.',
      '- Scan the QR code under any show to jump into assessments, training or interviews.',
      '- CJN complements trainers and portals instead of acting as a plain job board or course site.'
    ].join('\n'),
    bridge: 'Watch the live channel on cjnnow.com or pick any show question below.',
    cta: { id: 'watch_live', label: 'Watch live on CJN', url: '/r/watch_live?variant=A&path=exploring' },
    answer_id: 'cjn_what_is',
    follow_up_chips: [
      'What is CJN?',
      'Is CJN a job portal?',
      'What shows are on CJN?'
    ]
  },
  tour: {
    content: [
      'In 30 seconds: CJN is a live video channel connecting students, colleges and employers around real hiring shows.',
      'Around the clock on CJN:',
      '- Candidates practice, showcase projects, and pitch live for offers.',
      '- Colleges present their campus and preparation through infomercials and TPO Showcase.',
      '- Employers share CJN video job shows and watch candidates perform before interviewing.'
    ].join('\n'),
    bridge: 'Ask about any specific CJN show or role to dive deeper.',
    cta: { id: 'watch_live', label: 'See CJN shows live', url: '/r/watch_live?variant=A&path=tour' },
    answer_id: 'cjn_tour_30s',
    follow_up_chips: [
      'How does CJN work?',
      'What is Talent Parade?',
      'How will CJN help our college placements?'
    ]
  }
};

const DEFAULT_WELCOME = {
  id: 'welcome-init',
  sender: 'assistant',
  content: "Hello! 👋 Welcome to CJN (Continuous Job Network).\n\nI'm your CJN Assistant. How may I help you today?\n\nFeel free to ask me about jobs, internships, career opportunities, skill development, or anything related to CJN. 😊",
  product: 'CJN',
  confidence: 1.0,
  sources: ['https://cjnnow.com/'],
  buttons: [
    { id: 'btn_cand', label: "I'm a student or job seeker", path: 'candidate' },
    { id: 'btn_col', label: "I'm a college or TPO", path: 'college' },
    { id: 'btn_emp', label: "I'm an employer", path: 'employer' },
    { id: 'btn_exp', label: 'Just exploring CJN', path: 'exploring' },
    { id: 'btn_tour', label: 'Give me a 30-second tour', path: 'tour' }
  ]
};

export default function App() {
  const language = useLanguage();
  const [sessionId, setSessionId] = useState(null);
  const [messages, setMessages] = useState([DEFAULT_WELCOME]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  // Modals state
  const [isAssessmentOpen, setIsAssessmentOpen] = useState(false);
  const [isShareCardOpen, setIsShareCardOpen] = useState(false);
  const [isLeadModalOpen, setIsLeadModalOpen] = useState(false);
  const [leadDefaultPath, setLeadDefaultPath] = useState('candidate');
  const [cardScore, setCardScore] = useState(0);

  const messagesEndRef = useRef(null);

  const [starting, setStarting] = useState(true);
  const token = useRef(null);
  const initialized = useRef(false);

  async function handleResetSession() {
    setStarting(true);
    setError(null);
    try {
      const res = await fetch('/api/session', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        signal: AbortSignal.timeout(15000), body: JSON.stringify({ persona: 'student' })
      });
      if (!res.ok) throw Error();
      const data = await res.json();
      token.current = data.deletion_token;
      setSessionId(data.session_id);
      setMessages([{ ...DEFAULT_WELCOME, id: 'welcome',
        content: data.opening_message || DEFAULT_WELCOME.content,
        buttons: data.initial_buttons || DEFAULT_WELCOME.buttons }]);
    } catch {
      setError('Could not start a chat. Use New Chat to retry.');
    } finally {
      setStarting(false);
    }
  }

  async function eraseSession() {
    if (!window.confirm('Permanently erase this chat, its leads and share cards?')) return;
    setStarting(true);
    try {
      const res = await fetch('/api/data', {
        method: 'DELETE', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ session_id: sessionId, deletion_token: token.current })
      });
      if (!res.ok) throw Error();
      setMessages([]);
      setSessionId(null);
      await handleResetSession();
    } catch {
      setError('Could not confirm deletion. Please retry.');
      setStarting(false);
    }
  }

  useEffect(() => {
    if (initialized.current) return;
    initialized.current = true;
    handleResetSession();
  }, []);

  useEffect(() => {
    if (starting || messages.length <= 1) {
      messagesEndRef.current?.parentElement?.scrollTo({ top: 0, behavior: 'instant' });
      return;
    }
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, loading, starting]);

  const revealTextProgressively = (targetMsgId, fullText) => {
    const words = (fullText || '').split(' ');
    if (words.length <= 4) {
      setMessages((prev) =>
        prev.map((m) => (m.id === targetMsgId ? { ...m, content: fullText } : m))
      );
      return;
    }
    let idx = 0;
    const step = Math.max(2, Math.ceil(words.length / 18));
    const timer = setInterval(() => {
      idx = Math.min(words.length, idx + step);
      const partial = words.slice(0, idx).join(' ');
      setMessages((prev) =>
        prev.map((m) => (m.id === targetMsgId ? { ...m, content: partial } : m))
      );
      if (idx >= words.length) {
        clearInterval(timer);
      }
    }, 16);
  };

  const handleSendMessage = async (text, forced) => {
    if (!text.trim() || loading || starting || !sessionId) return;
    if (language.local) {
      const id = crypto.randomUUID?.() || Date.now();
      setMessages(prev => [...prev,
        {id:'user-'+id, sender:'user', content:text},
        {...language.answer(text, forced, prev.at(-1)), id:'guide-'+id}
      ]);
      return;
    }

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
        signal: AbortSignal.timeout(60000),
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message: text
        })
      });

      if ([404, 405].includes(res.status)) {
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
                  content: '',
                  answer_id: data.answer_id || null,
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
        revealTextProgressively(asstMsgId, data.answer || '');
        return;
      }

      if (!res.ok) throw Error(String(res.status));
      let complete = false;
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
                          answer_id: ev.answer_id || ev.card_id || null,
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
                accumulatedText += ev.token;
                setMessages((prev) =>
                  prev.map((m) =>
                    m.id === asstMsgId ? { ...m, content: accumulatedText } : m
                  )
                );
              } else if (ev.type === 'done') {
                complete = true;
                setMessages((prev) =>
                  prev.map((m) =>
                    m.id === asstMsgId ? { ...m, content: ev.full_answer || accumulatedText } : m
                  )
                );
              }
            } catch {
              throw Error('Invalid stream');
            }
          }
        }
      }
      if (!complete) throw Error('Incomplete stream');
    } catch (err) {
      setMessages(prev => prev.filter(m => m.id !== asstMsgId));
      setError(err.message === '429' ? 'Too many requests. Please wait a minute.' :
        'Your answer was interrupted. Please send your question again.');
    } finally {
      setLoading(false);
    }
  };

  const handleActionClick = (btn) => {
    if (!sessionId || loading || starting) return;
    const pathKey = btn.path || 'exploring';
    if (language.local) return handleSendMessage(btn.label, paths[pathKey]);
    const intro = PATH_INTROS[pathKey] || PATH_INTROS.exploring;
    const asstId = 'asst-path-' + Date.now();
    const userMsg = {
      id: 'msg-path-' + Date.now(),
      sender: 'user',
      content: btn.label,
      timestamp: new Date().toISOString()
    };
    const botMsg = {
      id: asstId,
      sender: 'assistant',
      content: '',
      answer_id: intro.answer_id || pathKey,
      product: 'CJN',
      confidence: 1.0,
      sources: ['https://cjnnow.com/'],
      bridge: intro.bridge,
      cta: intro.cta,
      follow_up_chips: intro.follow_up_chips,
      timestamp: new Date().toISOString()
    };
    setMessages((prev) => [...prev, userMsg, botMsg]);
    revealTextProgressively(asstId, intro.content);
  };

  const handleFeedback = async (messageId, rating, answerId = null) => {
    try {
      const response = await fetch('/api/feedback', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          message_id: messageId,
          answer_id: answerId,
          rating: rating
        })
      });
      if (!response.ok) throw Error();
      return true;
    } catch (err) {
      setError('Feedback was not saved. Please retry.');
      return false;
    }
  };

  const handleOpenShareCardFromScore = (score) => {
    setCardScore(score);
    setIsShareCardOpen(true);
  };

  return (
    <div className="min-h-[100dvh] bg-gradient-to-br from-slate-100 via-indigo-50 to-teal-50 flex items-center justify-center sm:p-3 md:p-5 selection:bg-blue-100 font-sans">
      <div className="flex flex-col h-[100dvh] sm:h-[92vh] max-w-4xl w-full mx-auto bg-slate-50 sm:rounded-2xl shadow-xl shadow-slate-200/70 border-x sm:border border-slate-200/90 overflow-hidden relative">
        <ChatHeader key={sessionId}
          sessionId={sessionId}
          isGenerating={loading}
          starting={starting}
          onErase={eraseSession}
          onResetSession={handleResetSession}
          onOpenAssessment={() => setIsAssessmentOpen(true)}
          onOpenLeadModal={() => {
            setLeadDefaultPath('candidate');
            setIsLeadModalOpen(true);
          }}
        />

      <LanguageBar language={language} disabled={loading}/>
      {error && (
        <div className="bg-rose-50 border-b border-rose-200 text-rose-700 px-4 py-2 text-xs font-medium flex items-center justify-between">
          <span>{error}</span>
          <button onClick={() => setError(null)} className="underline hover:no-underline">Dismiss</button>
        </div>
      )}

      {/* Messages Scroll Area */}
      <main className="flex-1 overflow-y-auto p-4 sm:p-6">
        {(starting || !sessionId) && <div role="status" className="text-slate-800 whitespace-pre-line">{language.welcome(DEFAULT_WELCOME).content}</div>}
        {!starting && sessionId && messages.map((msg, i) => (
          <MessageBubble
            key={msg.id}
            message={i===0 ? language.welcome(msg) : msg}
            onFeedback={handleFeedback}
            onSelectAction={handleActionClick}
            onSendMessage={q=>{
              const key=msg.next?.[msg.follow_up_chips?.indexOf(q)];
              handleSendMessage(!language.local && key ? language.englishQuestion(key) : q,key);
            }}
            onOpenLeadModal={(leadType) => {
              setLeadDefaultPath(leadType || 'candidate');
              setIsLeadModalOpen(true);
            }}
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

      <ChatInput language={language} onSendMessage={handleSendMessage} disabled={loading || starting || !sessionId} />

      {/* Interactive Modals */}
      <AssessmentModal key={sessionId + "-assessment-" + isAssessmentOpen}
        sessionId={sessionId}
        isOpen={isAssessmentOpen}
        onClose={() => setIsAssessmentOpen(false)}
        onOpenShareCard={handleOpenShareCardFromScore}
      />

      <ShareCardModal key={sessionId + "-card-" + cardScore}
        sessionId={sessionId}
        defaultScore={cardScore}
        isOpen={isShareCardOpen}
        onClose={() => setIsShareCardOpen(false)}
      />

      <LeadModal key={sessionId + "-lead-" + isLeadModalOpen}
        sessionId={sessionId}
        isOpen={isLeadModalOpen}
        onClose={() => setIsLeadModalOpen(false)}
        defaultPath={leadDefaultPath}
      />
      </div>
    </div>
  );
}
