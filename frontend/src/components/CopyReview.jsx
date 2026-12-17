import React, { useRef, useState } from 'react';
import { FileCheck2, X } from 'lucide-react';

const labels = {
  exact: ['Exact source match', 'text-emerald-700'],
  risk: ['Revise before use', 'text-rose-700'],
  missing: ['No evidence found', 'text-amber-800'],
  review: ['Check meaning', 'text-indigo-700']
};

export default function CopyReview() {
  const dialog = useRef(null);
  const [draft, setDraft] = useState('');
  const [results, setResults] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');

  async function review(event) {
    event.preventDefault();
    setBusy(true);
    setResults([]);
    setError('');
    try {
      const response = await fetch('/api/copy-review', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        signal: AbortSignal.timeout(30000), body: JSON.stringify({ text: draft })
      });
      if (response.status === 422) throw Error('Enter up to 8 lines, each under 301 characters.');
      if (response.status === 429) throw Error('Please wait a minute before checking again.');
      if (!response.ok) throw Error();
      setResults((await response.json()).reviews);
    } catch (err) {
      setError(err.message.startsWith('Enter') || err.message.startsWith('Please') ?
        err.message : 'Review unavailable. Your draft is still here. Please retry.');
    } finally {
      setBusy(false);
    }
  }

  return <>
    <button className="inline-flex items-center gap-1.5 rounded-xl bg-indigo-700 hover:bg-indigo-800 text-white px-3 py-2 text-xs font-semibold"
      onClick={() => dialog.current.showModal()}><FileCheck2 size={15}/>Check copy</button>
    <dialog ref={dialog} aria-labelledby="review-title"
      className="m-auto rounded-2xl max-h-[90dvh] w-[94vw] max-w-xl text-slate-900 shadow-2xl backdrop:bg-slate-950/50">
      <div className="sticky top-0 bg-white px-5 pt-5 pb-3 flex justify-between items-center border-b">
        <h2 id="review-title" className="font-semibold text-lg">CJN campaign copy review</h2>
        <button aria-label="Close review" onClick={() => dialog.current.close()}><X size={20}/></button>
      </div>
      <form className="p-5 space-y-3" onSubmit={review}>
        <label htmlFor="draft" className="block text-sm">Paste one claim per line. The local model compares up to eight claims with confirmed CJN material.</label>
        <textarea id="draft" value={draft} maxLength={1500} rows={5} disabled={busy}
          onChange={e => { setDraft(e.target.value); setResults([]); setError(''); }}
          className="w-full border rounded-xl text-sm p-3 focus:ring-2 focus:ring-indigo-500"
          placeholder="CJN stands for Continuous Job Network."/>
        <div className="flex items-center justify-between gap-3">
          <span className="text-xs text-slate-500">Drafts are not saved to the database.</span>
          <button disabled={busy || !draft.trim()} className="shrink-0 bg-indigo-700 disabled:opacity-50 text-white font-semibold text-sm px-4 py-2 rounded-xl">
            {busy ? 'Checking…' : 'Review claims'}
          </button>
        </div>
        {error && <p role="alert" className="text-rose-700 text-sm">{error}</p>}
        <div aria-live="polite" className="space-y-3">
          {results.map(({claim,status,reason,evidence}, i) =>
            <article key={i} className="bg-slate-50 border rounded-xl p-4 text-sm break-words">
              <h3 className={'font-semibold ' + labels[status][1]}>{labels[status][0]}</h3>
              <p className="mt-1 font-medium">{claim}</p>
              <p className="text-slate-600 text-xs mt-1">{reason}</p>
              {evidence && <blockquote className="mt-3 border-l-2 border-indigo-300 pl-3">
                <p className="text-xs text-indigo-700 mb-1">CJN knowledge base · §{evidence.section} · {evidence.id}</p>
                {evidence.text}
              </blockquote>}
            </article>)}
        </div>
      </form>
    </dialog>
  </>;
}
