import React, { useState, useEffect } from 'react';
import { X, ShieldCheck, CheckCircle2, Loader2 } from 'lucide-react';

const LEAD_TYPE_OPTIONS = [
  { value: 'employer', label: 'Employer (Hiring / Job Posting)' },
  { value: 'college', label: 'College / TPO (Campus Partnership)' },
  { value: 'sponsor', label: 'Sponsor (Show Sponsorship / Ads)' },
  { value: 'intern', label: 'Internship Applicant' },
  { value: 'general', label: 'General Student Enquiry' },
];

function defaultLeadTypeForPath(defaultPath) {
  if (defaultPath === 'college') return 'college';
  if (defaultPath === 'employer') return 'employer';
  if (defaultPath === 'sponsor') return 'sponsor';
  if (defaultPath === 'intern') return 'intern';
  return 'general';
}

export default function LeadModal({ sessionId, isOpen, onClose, defaultPath = 'candidate' }) {
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [phone, setPhone] = useState('');
  const [leadType, setLeadType] = useState(() => defaultLeadTypeForPath(defaultPath));
  const [role, setRole] = useState('');
  const [organization, setOrganization] = useState('');
  const [message, setMessage] = useState('');
  const [consent, setConsent] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    setLeadType(defaultLeadTypeForPath(defaultPath));
    if (isOpen) {
      setError(null);
    }
  }, [defaultPath, isOpen]);

  if (!isOpen) return null;

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (submitting) return;
    setError(null);

    const trimmedName = name.trim();
    const trimmedEmail = email.trim();

    if (trimmedName.length < 2) {
      setError('Please enter your full name (at least 2 characters).');
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)) {
      setError('Please enter a valid email address.');
      return;
    }
    if (!consent) {
      setError('You must check the consent box to proceed under DPDP guidelines.');
      return;
    }

    setSubmitting(true);
    try {
      const payload = {
        session_id: sessionId || null,
        name: trimmedName,
        email: trimmedEmail,
        organization: organization.trim() || null,
        role: role.trim() || null,
        phone: phone.trim() || null,
        message: message.trim() || null,
        leadType,
        source: 'chatbot',
        landingPage: typeof window !== 'undefined' ? window.location.href : null,
        consent: true,
        is_institution: ['college', 'employer', 'sponsor'].includes(leadType),
      };

      const res = await fetch('/api/lead', {
        method: 'POST',
        signal: AbortSignal.timeout(20000),
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });

      const data = await res.json().catch(() => ({}));
      if (!res.ok || data?.official_ok !== true) {
        const msg =
          typeof data?.detail === 'string'
            ? data.detail
            : typeof data?.error === 'string'
            ? data.error
            : 'Unable to submit your request. Please check your details and try again.';
        throw new Error(msg);
      }

      setSubmitted(true);
    } catch (err) {
      setError(err?.message || 'Submission failed. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-xs">
      <div className="bg-white rounded-2xl shadow-2xl max-w-md w-full max-h-[90dvh] overflow-y-auto border border-slate-200">
        {/* Header */}
        <div className="px-6 py-4 bg-slate-900 text-white flex items-center justify-between">
          <div className="flex items-center gap-2">
            <ShieldCheck size={18} className="text-emerald-400" />
            <div>
              <h3 className="font-semibold text-sm">Talk to the CJN team</h3>
              <p className="text-xs text-slate-400">We use your details only to reply to this request.</p>
            </div>
          </div>
          <button aria-label="Close" onClick={onClose} className="text-slate-400 hover:text-white p-1 rounded-md">
            <X size={18} />
          </button>
        </div>

        {/* Content */}
        <div className="p-6">
          {!submitted ? (
            <form onSubmit={handleSubmit} className="space-y-3">
              {error && (
                <div role="alert" className="p-2.5 bg-rose-50 border border-rose-200 rounded-lg text-xs text-rose-700">
                  {error}
                </div>
              )}

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Full Name *</label>
                <input
                  type="text"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  placeholder="e.g. Alex Johnson"
                  required
                  disabled={submitting}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-600 focus:outline-none disabled:bg-slate-50"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Email Address *</label>
                <input
                  type="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="e.g. alex@company.com"
                  required
                  disabled={submitting}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-600 focus:outline-none disabled:bg-slate-50"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Enquiry Type *</label>
                <select
                  value={leadType}
                  onChange={(e) => setLeadType(e.target.value)}
                  disabled={submitting}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs bg-white focus:ring-2 focus:ring-blue-600 focus:outline-none disabled:bg-slate-50"
                >
                  {LEAD_TYPE_OPTIONS.map((opt) => (
                    <option key={opt.value} value={opt.value}>
                      {opt.label}
                    </option>
                  ))}
                </select>
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Phone / WhatsApp</label>
                  <input
                    type="tel"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="e.g. 9876543210"
                    disabled={submitting}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-600 focus:outline-none disabled:bg-slate-50"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-700 mb-1">Role / Designation</label>
                  <input
                    type="text"
                    value={role}
                    onChange={(e) => setRole(e.target.value)}
                    placeholder="e.g. HR Manager, TPO"
                    disabled={submitting}
                    className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-600 focus:outline-none disabled:bg-slate-50"
                  />
                </div>
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Organization / College / Brand</label>
                <input
                  type="text"
                  value={organization}
                  onChange={(e) => setOrganization(e.target.value)}
                  placeholder="e.g. Company, College, or Brand name"
                  disabled={submitting}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-600 focus:outline-none disabled:bg-slate-50"
                />
              </div>

              <div>
                <label className="block text-xs font-semibold text-slate-700 mb-1">Question or Request</label>
                <textarea
                  rows={2}
                  value={message}
                  onChange={(e) => setMessage(e.target.value)}
                  placeholder="Share your question for the CJN team..."
                  disabled={submitting}
                  className="w-full px-3 py-2 border border-slate-300 rounded-xl text-xs focus:ring-2 focus:ring-blue-600 focus:outline-none disabled:bg-slate-50"
                />
              </div>

              {/* Mandatory DPDP Consent Checkbox */}
              <div className="pt-1">
                <label className="flex items-start gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={consent}
                    onChange={(e) => setConsent(e.target.checked)}
                    disabled={submitting}
                    className="mt-0.5 rounded border-slate-300 text-blue-600 focus:ring-blue-500"
                    required
                  />
                  <span className="text-[11px] text-slate-600 leading-tight">
                    I agree to be contacted by the CJN (Continuous Job Network) team to reply to this request.
                  </span>
                </label>
              </div>

              <div className="pt-3 flex justify-end gap-2 border-t border-slate-100">
                <button
                  type="button"
                  onClick={onClose}
                  disabled={submitting}
                  className="px-4 py-2 border border-slate-200 rounded-xl text-xs text-slate-600 hover:bg-slate-50 font-medium disabled:opacity-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={submitting}
                  className="inline-flex items-center gap-1.5 px-5 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-medium shadow-xs disabled:opacity-50 transition"
                >
                  {submitting && <Loader2 size={14} className="animate-spin" />}
                  {submitting ? 'Submitting...' : 'Submit Request'}
                </button>
              </div>
            </form>
          ) : (
            <div className="text-center py-6 space-y-3">
              <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-emerald-50 text-emerald-600 mb-1">
                <CheckCircle2 size={24} />
              </div>
              <h4 className="font-semibold text-slate-900 text-sm">Thank You for Connecting!</h4>
              <p className="text-xs text-slate-600 leading-relaxed max-w-xs mx-auto">
                Your consented request has been sent to the CJN team and recorded. You can now return to the conversation.
              </p>
              <button
                onClick={onClose}
                className="mt-3 px-6 py-2 bg-slate-900 text-white rounded-xl text-xs font-medium hover:bg-slate-800 transition"
              >
                Return to Chat
              </button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
