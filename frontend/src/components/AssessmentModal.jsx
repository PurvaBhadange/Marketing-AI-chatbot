import React, { useState } from 'react';
import { X, CheckCircle2, ArrowRight, ArrowLeft, Award, Sparkles } from 'lucide-react';

const QUESTIONS = [
  { id: 'q1_skills', title: 'Technical Problem Solving', q: 'How comfortable are you solving problems in your core technical domain?', options: ['Beginner, still learning basics', 'Familiar with coursework fundamentals', 'Can independently build functional projects', 'Highly confident solving complex challenges'] },
  { id: 'q2_projects', title: 'Hands-on Projects', q: 'How many hands-on academic or personal projects have you built?', options: ['No practical projects yet', 'One standard academic project', '2-3 solid end-to-end projects', 'Multiple deployed or open-source projects'] },
  { id: 'q3_resume_status', title: 'Resume Quality', q: 'What is the current status of your resume?', options: ['No formal resume created yet', 'Rough draft with coursework listed', 'Structured single-page resume with project highlights', 'Professionally formatted and reviewed by industry mentors'] },
  { id: 'q4_resume_ats', title: 'ATS Alignment', q: 'Have you tested your resume for ATS keyword alignment and readability?', options: ['Not familiar with ATS scanners', 'Know what it is, but have not tested', 'Used basic online checkers to optimize format', 'Fully aligned with target job descriptions and keywords'] },
  { id: 'q5_mock_interviews', title: 'Mock Interview Practice', q: 'How many mock interviews (technical or HR) have you practiced?', options: ['Zero mock interviews so far', 'Practiced once or twice informally', '3 to 5 structured practice sessions', 'Extensive practice with regular feedback'] },
  { id: 'q6_star_method', title: 'STAR Articulation', q: 'How confident are you answering behavioral questions using the STAR method?', options: ['Not sure how to structure behavioral answers', 'Familiar with the concept, but freeze during questions', 'Have 2-3 prepared stories structured around STAR', 'Comfortable articulating impact and leadership naturally'] },
  { id: 'q7_company_research', title: 'Employer Research', q: 'How thoroughly do you research target companies and employer culture?', options: ['Apply broadly without company-specific research', 'Quick glance at website before the interview', 'Research business models and required competencies', 'Analyze team culture, recent launches, and technology stack'] },
  { id: 'q8_group_discussion', title: 'Communication in Groups', q: 'How comfortable are you in group discussions or articulate presentations?', options: ['Very hesitant to speak in groups', 'Speak only when prompted by evaluators', 'Contribute logical points and listen actively', 'Lead group consensus and structure discussions constructively'] },
  { id: 'q9_timeline', title: 'Hiring Readiness Timeline', q: 'What is your placement or hiring timeline?', options: ['Just exploring, not active currently', 'Targeting drives in the next 6-12 months', 'Actively preparing for drives in 1-3 months', 'Actively attending hiring drives right now'] }
];

export default function AssessmentModal({ sessionId, isOpen, onClose, onOpenShareCard }) {
  const [step, setStep] = useState(0);
  const [answers, setAnswers] = useState({});
  const [submitting, setSubmitting] = useState(false);
  const [result, setResult] = useState(null);

  const [error, setError] = useState('');
  if (!isOpen) return null;

  const currentQ = QUESTIONS[step];
  const progressPct = Math.round(((step + 1) / QUESTIONS.length) * 100);

  const handleSelectOption = (val) => {
    setAnswers((prev) => ({ ...prev, [currentQ.id]: val }));
  };

  const handleNext = () => {
    if (step < QUESTIONS.length - 1) {
      setStep((prev) => prev + 1);
    } else {
      handleSubmit();
    }
  };

  const handlePrev = () => {
    if (step > 0) setStep((prev) => prev - 1);
  };

  const handleSubmit = async () => {
    setSubmitting(true);
    setError('');
    try {
      const res = await fetch('/api/assessment/submit', {
        method: 'POST', signal: AbortSignal.timeout(20000),
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          session_id: sessionId,
          path: 'job',
          answers: answers
        })
      });
      if (!res.ok) throw Error();
      const data = await res.json();
      setResult(data);
    } catch (err) {
      setError('Could not calculate your score. Please retry.');
    } finally {
      setSubmitting(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setAnswers({});
    setStep(0);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-xs">
      <div className="bg-white rounded-2xl shadow-2xl max-w-lg w-full max-h-[90dvh] overflow-y-auto border border-slate-200">
        {error && <p role="alert" className="bg-rose-50 text-rose-800 p-3 text-sm">{error}</p>}
        {/* Header */}
        <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
          <div>
            <h3 className="font-semibold text-sm">Placement Readiness Check</h3>
            <p className="text-xs text-slate-400">This assistant&apos;s own placement readiness check (not a CJN feature). Scored with a fixed rubric.</p>
          </div>
          <button aria-label="Close" onClick={onClose} className="text-slate-400 hover:text-white p-1 rounded-md">
            <X size={18} />
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          {!result ? (
            <div>
              {/* Progress bar */}
              <div className="mb-4">
                <div className="flex justify-between text-xs text-slate-500 mb-1">
                  <span>Question {step + 1} of {QUESTIONS.length}</span>
                  <span>{progressPct}% Completed</span>
                </div>
                <div className="w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
                  <div className="bg-blue-600 h-1.5 transition-all duration-300" style={{ width: `${progressPct}%` }}></div>
                </div>
              </div>

              {/* Question */}
              <div className="mb-6">
                <span className="text-[11px] font-semibold text-blue-600 uppercase tracking-wider">{currentQ.title}</span>
                <h4 className="text-sm font-semibold text-slate-900 mt-1">{currentQ.q}</h4>
              </div>

              {/* Options */}
              <div className="space-y-2 mb-6">
                {currentQ.options.map((opt, idx) => {
                  const isSelected = answers[currentQ.id] === idx;
                  return (
                    <button
                      key={idx}
                      onClick={() => handleSelectOption(idx)}
                      className={`w-full text-left p-3 rounded-xl border text-xs font-medium transition-all ${
                        isSelected
                          ? 'border-blue-600 bg-blue-50/50 text-blue-900 shadow-xs'
                          : 'border-slate-200 hover:border-slate-300 text-slate-700 bg-white'
                      }`}
                    >
                      <div className="flex items-center gap-2">
                        <span className={`w-4 h-4 rounded-full border flex items-center justify-center text-[10px] ${
                          isSelected ? 'border-blue-600 bg-blue-600 text-white' : 'border-slate-300'
                        }`}>
                          {isSelected && <CheckCircle2 size={12} />}
                        </span>
                        <span>{opt}</span>
                      </div>
                    </button>
                  );
                })}
              </div>

              {/* Navigation */}
              <div className="flex justify-between items-center pt-3 border-t border-slate-100">
                <button
                  onClick={handlePrev}
                  disabled={step === 0}
                  className="flex items-center gap-1 text-xs text-slate-500 hover:text-slate-800 disabled:opacity-30"
                >
                  <ArrowLeft size={14} /> Back
                </button>
                <button
                  onClick={handleNext}
                  disabled={answers[currentQ.id] === undefined || submitting}
                  className="flex items-center gap-1 px-4 py-2 rounded-xl bg-blue-600 text-white font-medium text-xs hover:bg-blue-700 disabled:opacity-40 transition-colors"
                >
                  {submitting ? 'Calculating...' : step === QUESTIONS.length - 1 ? 'Calculate Score' : 'Next'}
                  <ArrowRight size={14} />
                </button>
              </div>
            </div>
          ) : (
            /* Result Screen */
            <div className="space-y-4">
              <div className="text-center py-2">
                <div className="inline-flex items-center justify-center w-14 h-14 rounded-full bg-blue-50 border border-blue-200 text-blue-600 font-bold text-xl mb-2">
                  {result.score}
                </div>
                <h4 className="font-semibold text-slate-900 text-sm">Your Placement Readiness Score</h4>
                <p className="text-xs text-slate-500 mt-0.5">Focus Area: <strong className="text-blue-700 capitalize">{result.weakest_area}</strong></p>
              </div>

              {/* Coaching summary */}
              <div className="p-3 bg-slate-50 rounded-xl border border-slate-200 text-xs text-slate-700 leading-relaxed">
                {result.coaching_summary}
              </div>

              {/* Action Buttons */}
              <div className="pt-2 flex flex-col gap-2">
                <a
                  href={result.cta?.url || '/r/job_interview'}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="w-full flex items-center justify-center gap-2 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-700 text-white font-medium text-xs transition shadow-xs text-center"
                >
                  <span>{result.cta?.label || 'Practice on CJN'}</span>
                  <ArrowRight size={14} />
                </a>

                <button
                  onClick={() => {
                    onClose();
                    onOpenShareCard(result.score);
                  }}
                  className="w-full flex items-center justify-center gap-2 py-2.5 rounded-xl border border-slate-300 hover:bg-slate-50 text-slate-800 font-medium text-xs transition"
                >
                  <Award size={14} className="text-amber-600" />
                  <span>Generate Branded Share Card</span>
                </button>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
