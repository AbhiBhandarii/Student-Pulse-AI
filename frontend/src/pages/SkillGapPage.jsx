import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  GitCompare,
  Sparkles,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  Milestone,
  Youtube,
  BookOpen,
  ExternalLink,
  ShieldAlert,
  X,
  ArrowRight
} from 'lucide-react';
import api from '../services/api';
import YouTubeModal from '../components/YouTubeModal';

const TARGET_ROLES = [
  'Java Developer', 'Python Developer', 'Full Stack Developer', 'Frontend Developer',
  'Backend Developer', 'Data Analyst', 'Data Scientist', 'AI/ML Engineer', 'Software Engineer'
];

const SkillGapPage = () => {
  const [selectedRole, setSelectedRole] = useState('Java Developer');
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [youtubeSkill, setYoutubeSkill] = useState('');
  const navigate = useNavigate();

  // 10-Question HARD Mastery Check State
  const [masteryOpen, setMasteryOpen] = useState(false);
  const [masterySkill, setMasterySkill] = useState('');
  const [masteryQuestions, setMasteryQuestions] = useState([]);
  const [masteryAnswers, setMasteryAnswers] = useState({});
  const [masteryResult, setMasteryResult] = useState(null);
  const [masteryLoading, setMasteryLoading] = useState(false);

  const runAnalysis = async (role) => {
    setLoading(true);
    setError('');
    try {
      const res = await api.post('/analysis/skill-gap', { target_role: role });
      setAnalysis(res.data);
    } catch {
      setError('Could not run skill gap analysis.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    runAnalysis(selectedRole);
  }, [selectedRole]);

  const startMasteryCheck = async (skillName) => {
    setMasterySkill(skillName);
    setMasteryOpen(true);
    setMasteryResult(null);
    setMasteryAnswers({});
    setMasteryLoading(true);
    try {
      const res = await api.post('/analysis/mastery-check/start', { skill_name: skillName });
      setMasteryQuestions(res.data.questions || []);
    } catch {
      setError('Could not load 10-question HARD mastery check.');
      setMasteryOpen(false);
    } finally {
      setMasteryLoading(false);
    }
  };

  const submitMasteryCheck = async () => {
    if (Object.keys(masteryAnswers).length === 0) return;
    setMasteryLoading(true);
    try {
      const res = await api.post('/analysis/mastery-check/submit', {
        skill_name: masterySkill,
        answers: Object.entries(masteryAnswers).map(([qId, ans]) => ({
          question_id: parseInt(qId, 10),
          selected_answer: ans
        }))
      });
      setMasteryResult(res.data);
      runAnalysis(selectedRole);
    } catch {
      setError('Failed to submit mastery check.');
    } finally {
      setMasteryLoading(false);
    }
  };

  const ResourceStrip = ({ item }) => (
    <div className="flex flex-wrap gap-1.5 pt-2">
      {item.docs?.url && (
        <a href={item.docs.url} target="_blank" rel="noreferrer" className="studio-badge bg-[var(--bg-subtle)] hover:bg-limepulse-400 hover:text-ink text-[9px]">
          <BookOpen className="w-2.5 h-2.5" /> Docs <ExternalLink className="w-2.5 h-2.5" />
        </a>
      )}
      <button onClick={() => setYoutubeSkill(item.skill_name)} className="studio-badge bg-coral-500 text-white cursor-pointer text-[9px]">
        <Youtube className="w-2.5 h-2.5" /> YouTube
      </button>
    </div>
  );

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="studio-card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="studio-badge bg-iris-500 text-white">
            <GitCompare className="w-3 h-3" /> EMBEDDED DOCS + YOUTUBE + 10-Q HARD GATE
          </span>
          <h2 className="text-2xl font-display font-bold">AI Skill Gap Analysis</h2>
          <p className="text-xs studio-muted max-w-2xl">
            Every skill embeds official docs and YouTube playlists directly. To promote a skill to <strong>Strong Skills</strong>, pass a mandatory <strong>10-question HARD mastery check</strong> (7/10).
          </p>
        </div>

        <select value={selectedRole} onChange={(e) => setSelectedRole(e.target.value)} className="studio-input !w-full md:!w-60 font-bold">
          {TARGET_ROLES.map(r => <option key={r} value={r}>{r}</option>)}
        </select>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold">{error}</div>
      )}

      {loading ? (
        <div className="py-16 text-center text-xs font-mono studio-muted">Analyzing skill gaps for {selectedRole}...</div>
      ) : analysis && (
        <div className="space-y-6">
          <div className="studio-card p-6 bg-ink text-white dark:bg-ink-panel flex flex-col lg:flex-row lg:items-center justify-between gap-5">
            <div className="space-y-2 max-w-2xl">
              <div className="flex flex-wrap items-center gap-2">
                <span className="studio-badge bg-limepulse-400 text-ink"><Sparkles className="w-3 h-3" /> AI SYNTHESIS</span>
                {analysis.is_fallback && <span className="studio-badge bg-white/10 text-white border-white/30">Rule-based Engine</span>}
              </div>
              <p className="text-xs text-slate-200 leading-relaxed">{analysis.ai_insights}</p>
            </div>
            <div className="flex items-center gap-4 shrink-0">
              <div className="text-center">
                <span className="font-display font-bold text-3xl text-limepulse-400">{analysis.readiness_percentage}%</span>
                <p className="text-[10px] font-mono text-slate-300">Role Match</p>
              </div>
              <button onClick={() => navigate(`/roadmap?skill=${encodeURIComponent(selectedRole === 'Java Developer' ? 'Core Java' : selectedRole === 'Python Developer' ? 'Python' : selectedRole)}`)} className="studio-btn bg-limepulse-400 text-ink px-4 py-2.5 text-xs">
                <Milestone className="w-3.5 h-3.5" /> Open Roadmap
              </button>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
            {/* Missing Skills */}
            <div className="studio-card p-5 space-y-3 border-coral-500">
              <div className="flex items-center justify-between">
                <h3 className="font-display font-bold text-sm flex items-center gap-2"><XCircle className="w-4 h-4 text-coral-500" /> Missing Skills</h3>
                <span className="studio-badge bg-coral-500 text-white">{analysis.missing_skills.length}</span>
              </div>
              <div className="space-y-3">
                {analysis.missing_skills.map((s) => (
                  <div key={s.skill_name} className="p-3.5 studio-card-soft space-y-1.5 text-xs">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-bold">{s.skill_name}</span>
                      <span className="studio-badge bg-coral-100 text-coral-600 border-coral-500 text-[9px]">{s.priority}</span>
                    </div>
                    <p className="text-[11px] studio-muted">{s.gap_reason}</p>
                    <ResourceStrip item={s} />
                    <button onClick={() => startMasteryCheck(s.skill_name)} className="studio-btn bg-limepulse-400 text-ink w-full py-1.5 text-[11px] mt-1">
                      <ShieldAlert className="w-3 h-3" /> Learned? Pass 10-Q Hard Check
                    </button>
                  </div>
                ))}
              </div>
            </div>

            {/* Needs Improvement */}
            <div className="studio-card p-5 space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="font-display font-bold text-sm flex items-center gap-2"><AlertTriangle className="w-4 h-4 text-amber-500" /> Needs Improvement</h3>
                <span className="studio-badge bg-limepulse-400 text-ink">{analysis.improving_skills.length}</span>
              </div>
              <div className="space-y-3">
                {analysis.improving_skills.map((s) => (
                  <div key={s.skill_name} className="p-3.5 studio-card-soft space-y-1.5 text-xs">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-bold">{s.skill_name}</span>
                      <span className="studio-badge bg-[var(--bg-subtle)] text-[9px]">{s.student_level}</span>
                    </div>
                    <p className="text-[11px] studio-muted">{s.gap_reason}</p>
                    <ResourceStrip item={s} />
                    <button onClick={() => startMasteryCheck(s.skill_name)} className="studio-btn studio-btn-accent w-full py-1.5 text-[11px] mt-1">
                      <ShieldAlert className="w-3 h-3" /> Promote → 10-Q Hard Check
                    </button>
                  </div>
                ))}
              </div>
            </div>

            {/* Strong Skills */}
            <div className="studio-card p-5 space-y-3 border-mint-500">
              <div className="flex items-center justify-between">
                <h3 className="font-display font-bold text-sm flex items-center gap-2"><CheckCircle2 className="w-4 h-4 text-mint-500" /> Strong Skills</h3>
                <span className="studio-badge bg-mint-500 text-ink">{analysis.strong_skills.length}</span>
              </div>
              <div className="space-y-3">
                {analysis.strong_skills.length === 0 ? (
                  <p className="text-xs studio-muted text-center py-6">Pass a 10-Q HARD mastery check to promote a skill here.</p>
                ) : analysis.strong_skills.map((s) => (
                  <div key={s.skill_name} className="p-3.5 studio-card-soft space-y-1.5 text-xs">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-bold">{s.skill_name}</span>
                      <span className="studio-badge bg-mint-500 text-ink text-[9px]">
                        {s.assessment_score ? `${s.assessment_score}%` : s.student_level}
                      </span>
                    </div>
                    <p className="text-[11px] studio-muted">{s.gap_reason}</p>
                    <ResourceStrip item={s} />
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* 10-Question HARD Mastery Check Modal */}
      {masteryOpen && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/65 backdrop-blur-sm p-4" onClick={() => setMasteryOpen(false)}>
          <div className="studio-card max-w-2xl w-full p-6 max-h-[88vh] overflow-y-auto space-y-4" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-start justify-between gap-3">
              <div>
                <span className="studio-badge bg-coral-500 text-white mb-1">10-QUESTION HARD MASTERY GATE</span>
                <h3 className="font-display font-bold text-xl">Verify Mastery: {masterySkill}</h3>
                <p className="text-xs studio-muted">Score at least 7/10 to promote this skill into Strong Skills.</p>
              </div>
              <button onClick={() => setMasteryOpen(false)} className="p-1.5 rounded-lg studio-subtle"><X className="w-4 h-4" /></button>
            </div>

            {masteryLoading ? (
              <div className="py-12 text-center text-xs font-mono studio-muted">Preparing 10 HARD verification questions...</div>
            ) : masteryResult ? (
              <div className="space-y-4">
                <div className={`p-5 rounded-2xl border-[1.5px] text-center space-y-2 ${
                  masteryResult.passed ? 'bg-limepulse-400 text-ink border-ink' : 'bg-coral-100 text-coral-600 border-coral-500'
                }`}>
                  <h4 className="font-display font-bold text-2xl">
                    {masteryResult.passed ? 'Promoted to Strong Skills!' : 'Not Yet Promoted'} ({masteryResult.score}/{masteryResult.total})
                  </h4>
                  <p className="text-xs">{masteryResult.message}</p>
                </div>

                {masteryResult.weak_concepts?.length > 0 && (
                  <div className="p-4 rounded-xl studio-subtle space-y-2 text-xs">
                    <span className="font-mono font-bold uppercase text-[10px]">Concepts to Revise:</span>
                    <div className="flex flex-wrap gap-1.5">
                      {masteryResult.weak_concepts.map(c => (
                        <span key={c} className="studio-badge bg-coral-500 text-white">{c}</span>
                      ))}
                    </div>
                    <div className="flex flex-wrap gap-2 pt-2">
                      {masteryResult.docs?.url && (
                        <a href={masteryResult.docs.url} target="_blank" rel="noreferrer" className="studio-badge bg-[var(--bg-surface)]">
                          <BookOpen className="w-3 h-3" /> Read Docs
                        </a>
                      )}
                      <button onClick={() => setYoutubeSkill(masterySkill)} className="studio-badge bg-coral-500 text-white cursor-pointer">
                        <Youtube className="w-3 h-3" /> Watch YouTube Playlists
                      </button>
                    </div>
                  </div>
                )}

                <button onClick={() => setMasteryOpen(false)} className="studio-btn studio-btn-accent w-full py-2.5 text-xs">
                  Done <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            ) : (
              <div className="space-y-4">
                {masteryQuestions.map((q, idx) => (
                  <div key={q.id} className="p-4 studio-card-soft space-y-2.5 text-xs">
                    <p className="font-bold">Q{idx + 1}. {q.question_text}</p>
                    <div className="space-y-1.5">
                      {q.options.map((opt) => (
                        <button
                          key={opt}
                          type="button"
                          onClick={() => setMasteryAnswers(prev => ({ ...prev, [q.id]: opt }))}
                          className={`w-full text-left p-2.5 rounded-lg border-[1.5px] transition-colors ${
                            masteryAnswers[q.id] === opt
                              ? 'bg-limepulse-400 text-ink border-ink font-bold'
                              : 'bg-[var(--bg-subtle)] border-transparent hover:border-[var(--border-ink)]'
                          }`}
                        >
                          {opt}
                        </button>
                      ))}
                    </div>
                  </div>
                ))}
                <button
                  onClick={submitMasteryCheck}
                  disabled={Object.keys(masteryAnswers).length < masteryQuestions.length}
                  className="studio-btn bg-limepulse-400 text-ink w-full py-3 text-xs"
                >
                  Submit Mastery Check ({Object.keys(masteryAnswers).length}/{masteryQuestions.length})
                </button>
              </div>
            )}
          </div>
        </div>
      )}

      <YouTubeModal skillName={youtubeSkill} onClose={() => setYoutubeSkill('')} />
    </div>
  );
};

export default SkillGapPage;
