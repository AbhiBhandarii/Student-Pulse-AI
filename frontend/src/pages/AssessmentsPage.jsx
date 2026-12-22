import React, { useState, useEffect } from 'react';
import {
  CheckCircle2,
  XCircle,
  Award,
  AlertCircle,
  ArrowRight,
  RotateCcw,
  Sparkles,
  Share2,
  Printer,
  ShieldCheck,
  Shuffle
} from 'lucide-react';
import api from '../services/api';

const CATEGORIES = [
  'Programming Skills',
  'Data Structures and Algorithms',
  'Database Management',
  'Operating Systems',
  'Computer Networks',
  'Web Development',
  'Software Engineering',
  'Artificial Intelligence / Machine Learning',
  'Communication Skills',
  'Problem-Solving'
];

const CertificateCard = ({ cert, onClose }) => {
  if (!cert) return null;
  const shareUrl = `${window.location.origin}/assessments?cert=${cert.cert_code}`;
  const shareText = cert.passed
    ? `Proud to pass the ${cert.category} 50-question assessment on StudentPulse AI with ${cert.score}/${cert.total_questions} (${cert.percentage}%)! Certificate ID: ${cert.cert_code}`
    : `Just attempted the ${cert.category} 50-question challenge on StudentPulse AI (${cert.score}/${cert.total_questions}). Reviewing weak topics and coming back stronger!`;

  const linkedInUrl = `https://www.linkedin.com/sharing/share-offsite/?url=${encodeURIComponent(shareUrl)}`;
  const xUrl = `https://twitter.com/intent/tweet?text=${encodeURIComponent(shareText)}`;

  return (
    <div className="space-y-4">
      <div className={`print-surface studio-card p-6 sm:p-10 text-center space-y-5 relative overflow-hidden ${
        cert.passed ? 'bg-limepulse-400 text-ink' : 'bg-[var(--bg-surface)]'
      }`}>
        <div className="flex items-center justify-between text-[10px] font-mono uppercase font-bold opacity-80">
          <span>StudentPulse AI • Byte Force</span>
          <span>ID: {cert.cert_code}</span>
        </div>

        <div className={`w-16 h-16 rounded-2xl border-[2px] border-ink flex items-center justify-center mx-auto ${
          cert.passed ? 'bg-ink text-limepulse-400' : 'bg-coral-500 text-white'
        }`}>
          {cert.passed ? <ShieldCheck className="w-8 h-8" /> : <RotateCcw className="w-8 h-8" />}
        </div>

        <div className="space-y-1">
          <span className="studio-badge bg-[var(--bg-surface)] text-[var(--ink)]">
            {cert.passed ? 'VERIFIED PASS CERTIFICATE' : 'ATTEMPT SUMMARY CARD'}
          </span>
          <h3 className="text-3xl sm:text-4xl font-display font-bold tracking-tight pt-1">
            {cert.passed ? 'Certificate of Achievement' : 'Better Luck Next Time'}
          </h3>
          <p className="text-xs opacity-80 pt-1">
            {cert.passed ? 'Awarded to' : 'Recorded for'}
          </p>
          <p className="text-2xl font-display font-bold">{cert.student_name}</p>
        </div>

        <p className="text-sm max-w-lg mx-auto leading-relaxed">
          {cert.passed ? (
            <>For successfully passing the randomized 50-question <strong>{cert.category}</strong> assessment with a verified score of <strong>{cert.score}/{cert.total_questions} ({cert.percentage}%)</strong>.</>
          ) : (
            <>Scored <strong>{cert.score}/{cert.total_questions} ({cert.percentage}%)</strong> in <strong>{cert.category}</strong>. Passing threshold is <strong>40/50 (80%)</strong> — keep practicing and try again!</>
          )}
        </p>

        <div className="text-[11px] font-mono opacity-80 pt-2 border-t border-current/20">
          Issued on {new Date(cert.issued_at).toLocaleDateString()} • Passing Criteria: 40/50 (80%)
        </div>
      </div>

      {/* Share & Print Controls */}
      <div className="no-print flex flex-wrap items-center justify-center gap-2.5">
        <a href={linkedInUrl} target="_blank" rel="noreferrer" className="studio-btn studio-btn-accent px-4 py-2 text-xs">
          <Share2 className="w-3.5 h-3.5" /> Share on LinkedIn
        </a>
        <a href={xUrl} target="_blank" rel="noreferrer" className="studio-btn bg-ink text-white px-4 py-2 text-xs">
          <Share2 className="w-3.5 h-3.5" /> Share on X
        </a>
        <button onClick={() => window.print()} className="studio-btn bg-[var(--bg-subtle)] px-4 py-2 text-xs">
          <Printer className="w-3.5 h-3.5" /> Print / Save PDF
        </button>
        {onClose && (
          <button onClick={onClose} className="studio-btn bg-[var(--bg-surface)] px-4 py-2 text-xs">Close</button>
        )}
      </div>
    </div>
  );
};

const AssessmentsPage = () => {
  const [selectedCategory, setSelectedCategory] = useState(CATEGORIES[0]);
  const [questions, setQuestions] = useState([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answers, setAnswers] = useState({});
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState('');
  const [certificates, setCertificates] = useState([]);
  const [activeTab, setActiveTab] = useState('quiz');
  const [previewCert, setPreviewCert] = useState(null);

  const loadQuestions = async (cat) => {
    setLoading(true);
    setError('');
    setResult(null);
    setAnswers({});
    setCurrentIndex(0);
    try {
      const res = await api.get(`/assessments/questions?category=${encodeURIComponent(cat)}&count=50`);
      setQuestions(res.data || []);
    } catch {
      setError('Failed to load randomized 50-question assessment.');
    } finally {
      setLoading(false);
    }
  };

  const loadCertificates = async () => {
    try {
      const res = await api.get('/assessments/certificates');
      setCertificates(res.data || []);
    } catch { /* ignore */ }
  };

  useEffect(() => {
    loadQuestions(selectedCategory);
    loadCertificates();
  }, [selectedCategory]);

  const handleSubmit = async () => {
    if (Object.keys(answers).length === 0) {
      setError('Please answer questions before submitting.');
      return;
    }
    setError('');
    setSubmitting(true);
    try {
      const payload = {
        category: selectedCategory,
        answers: Object.entries(answers).map(([qId, ans]) => ({
          question_id: parseInt(qId, 10),
          selected_answer: ans
        }))
      };
      const res = await api.post('/assessments/submit', payload);
      setResult(res.data);
      loadCertificates();
    } catch (err) {
      setError(err.response?.data?.detail || 'Submission failed.');
    } finally {
      setSubmitting(false);
    }
  };

  const currentQ = questions[currentIndex];
  const answeredCount = Object.keys(answers).length;

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="studio-card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <div className="flex flex-wrap gap-2">
            <span className="studio-badge bg-limepulse-400 text-ink"><Shuffle className="w-3 h-3" /> RANDOMIZED EVERY ATTEMPT</span>
            <span className="studio-badge bg-iris-500 text-white"><Award className="w-3 h-3" /> PASS: 40 / 50 (80%)</span>
          </div>
          <h2 className="text-2xl font-display font-bold">Dynamic 50-Question Assessments</h2>
          <p className="text-xs studio-muted max-w-2xl">
            Every attempt shuffles both question order and choices. Score <strong>40/50 or higher</strong> to earn a shareable Pass Certificate for LinkedIn &amp; X.
          </p>
        </div>

        <div className="inline-flex gap-2 shrink-0">
          <button onClick={() => setActiveTab('quiz')} className={`studio-btn px-4 py-2 text-xs ${activeTab === 'quiz' ? 'studio-btn-accent' : 'bg-[var(--bg-subtle)]'}`}>
            Assessment
          </button>
          <button onClick={() => setActiveTab('certs')} className={`studio-btn px-4 py-2 text-xs ${activeTab === 'certs' ? 'studio-btn-accent' : 'bg-[var(--bg-subtle)]'}`}>
            My Certificates ({certificates.length})
          </button>
        </div>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {activeTab === 'certs' ? (
        previewCert ? (
          <CertificateCard cert={previewCert} onClose={() => setPreviewCert(null)} />
        ) : (
          <div className="studio-card p-6 space-y-4">
            <h3 className="font-display font-bold text-lg">Saved Certificates &amp; Attempt Cards</h3>
            {certificates.length === 0 ? (
              <p className="text-xs studio-muted py-10 text-center">Complete a 50-question assessment to generate your first certificate.</p>
            ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                {certificates.map((c) => (
                  <div key={c.cert_code} className="p-4 studio-card-soft flex items-center justify-between gap-3">
                    <div>
                      <span className={`studio-badge ${c.passed ? 'bg-limepulse-400 text-ink' : 'bg-coral-500 text-white'} mb-1`}>
                        {c.status_label}
                      </span>
                      <p className="font-display font-bold text-sm">{c.category}</p>
                      <p className="text-[11px] font-mono studio-muted">
                        {c.score}/{c.total_questions} ({c.percentage}%) • {c.cert_code}
                      </p>
                    </div>
                    <button onClick={() => setPreviewCert(c)} className="studio-btn bg-[var(--bg-subtle)] px-3 py-1.5 text-xs">
                      View / Share
                    </button>
                  </div>
                ))}
              </div>
            )}
          </div>
        )
      ) : (
        <>
          <div className="flex items-center gap-2 overflow-x-auto pb-1">
            {CATEGORIES.map((cat) => (
              <button
                key={cat}
                onClick={() => setSelectedCategory(cat)}
                className={`studio-btn px-3 py-1.5 text-xs whitespace-nowrap ${selectedCategory === cat ? 'bg-iris-500 text-white' : 'bg-[var(--bg-surface)]'}`}
              >
                {cat}
              </button>
            ))}
          </div>

          {result ? (
            <div className="space-y-6">
              <CertificateCard cert={result.certificate} />
              <div className="no-print flex justify-center">
                <button onClick={() => loadQuestions(selectedCategory)} className="studio-btn bg-limepulse-400 text-ink px-5 py-2.5 text-xs">
                  <Shuffle className="w-4 h-4" /> Take New Randomized Attempt
                </button>
              </div>
              {result.breakdown?.question_review?.length > 0 && (
                <div className="no-print studio-card p-6 space-y-3">
                  <h4 className="font-display font-bold text-base">Answer Review (showing up to 15)</h4>
                  {result.breakdown.question_review.slice(0, 15).map((r, i) => (
                    <div key={i} className={`p-3.5 rounded-xl border-[1.5px] text-xs space-y-1 ${
                      r.is_correct ? 'bg-mint-100/50 dark:bg-mint-500/10 border-mint-500' : 'bg-coral-100/50 dark:bg-coral-500/10 border-coral-500'
                    }`}>
                      <div className="flex justify-between gap-2 font-bold">
                        <span>{r.question_text}</span>
                        {r.is_correct ? <CheckCircle2 className="w-4 h-4 text-mint-600 shrink-0" /> : <XCircle className="w-4 h-4 text-coral-600 shrink-0" />}
                      </div>
                      {!r.is_correct && <p>Correct: <strong>{r.correct_answer}</strong></p>}
                      <p className="studio-muted">{r.explanation}</p>
                    </div>
                  ))}
                </div>
              )}
            </div>
          ) : loading ? (
            <div className="py-16 text-center text-xs font-mono studio-muted">Shuffling 50 topic-relevant questions...</div>
          ) : currentQ ? (
            <div className="studio-card p-6 space-y-5">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b-[1.5px] border-[var(--border-ink)]/15 pb-3">
                <div className="flex flex-wrap items-center gap-2">
                  <span className="font-mono font-bold text-xs">Question {currentIndex + 1} / {questions.length}</span>
                  <span className="studio-badge bg-[var(--bg-subtle)]">{currentQ.difficulty}</span>
                  <span className="studio-badge bg-limepulse-400 text-ink">{currentQ.skill_tag}</span>
                </div>
                <div className="flex items-center gap-3 text-xs font-mono">
                  <span className="studio-muted">Answered: {answeredCount}/{questions.length}</span>
                  <button onClick={handleSubmit} disabled={submitting || answeredCount === 0} className="studio-btn bg-coral-500 text-white px-3 py-1 text-[11px]">
                    Finish &amp; Score
                  </button>
                </div>
              </div>

              {/* Compact Progress Bar */}
              <div className="w-full h-2 rounded-full studio-subtle overflow-hidden">
                <div className="h-full transition-all" style={{ width: `${(answeredCount / questions.length) * 100}%`, background: 'var(--accent)' }} />
              </div>

              <p className="text-base sm:text-lg font-display font-bold leading-snug">{currentQ.question_text}</p>

              <div className="space-y-2.5">
                {currentQ.options.map((opt, idx) => {
                  const selected = answers[currentQ.id] === opt;
                  return (
                    <button
                      key={idx}
                      onClick={() => setAnswers(prev => ({ ...prev, [currentQ.id]: opt }))}
                      className={`w-full p-4 rounded-xl text-left text-xs font-semibold border-[1.5px] transition-all flex items-center justify-between gap-3 ${
                        selected
                          ? 'bg-limepulse-400 text-ink border-ink shadow-[3px_3px_0px_#111318]'
                          : 'bg-[var(--bg-subtle)] border-[var(--border-ink)]/40 hover:border-[var(--border-ink)]'
                      }`}
                    >
                      <div className="flex items-center gap-3">
                        <span className={`w-7 h-7 rounded-lg border-[1.5px] border-ink flex items-center justify-center font-mono font-bold text-xs shrink-0 ${
                          selected ? 'bg-ink text-limepulse-400' : 'bg-[var(--bg-surface)]'
                        }`}>
                          {String.fromCharCode(65 + idx)}
                        </span>
                        <span>{opt}</span>
                      </div>
                      {selected && <CheckCircle2 className="w-4 h-4 shrink-0" />}
                    </button>
                  );
                })}
              </div>

              <div className="flex flex-wrap items-center justify-between gap-3 pt-4 border-t-[1.5px] border-[var(--border-ink)]/15">
                <button onClick={() => setCurrentIndex(Math.max(0, currentIndex - 1))} disabled={currentIndex === 0} className="studio-btn bg-[var(--bg-subtle)] px-4 py-2 text-xs">
                  Previous
                </button>
                <div className="flex gap-2">
                  {currentIndex < questions.length - 1 ? (
                    <button onClick={() => setCurrentIndex(currentIndex + 1)} className="studio-btn studio-btn-accent px-5 py-2 text-xs">
                      Next <ArrowRight className="w-3.5 h-3.5" />
                    </button>
                  ) : (
                    <button onClick={handleSubmit} disabled={submitting} className="studio-btn bg-limepulse-400 text-ink px-6 py-2 text-xs">
                      <Sparkles className="w-3.5 h-3.5" />
                      <span>{submitting ? 'Grading 50 Qs...' : 'Submit & Get Certificate'}</span>
                    </button>
                  )}
                </div>
              </div>

              {/* Quick Question Jump Strip */}
              <div className="pt-2 flex flex-wrap gap-1">
                {questions.map((q, idx) => (
                  <button
                    key={q.id}
                    onClick={() => setCurrentIndex(idx)}
                    className={`w-6 h-6 rounded text-[10px] font-mono font-bold border transition-colors ${
                      idx === currentIndex
                        ? 'bg-ink text-limepulse-400 border-ink'
                        : answers[q.id]
                          ? 'bg-mint-500 text-ink border-ink'
                          : 'bg-[var(--bg-subtle)] border-[var(--border-ink)]/30'
                    }`}
                  >
                    {idx + 1}
                  </button>
                ))}
              </div>
            </div>
          ) : null}
        </>
      )}
    </div>
  );
};

export default AssessmentsPage;
