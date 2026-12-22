import React, { useState, useEffect } from 'react';
import {
  FolderGit2,
  CheckCircle2,
  Plus,
  ChevronDown,
  ChevronUp,
  Lightbulb
} from 'lucide-react';
import api from '../services/api';

const TARGET_ROLES = [
  'Java Developer', 'Python Developer', 'Full Stack Developer', 'Frontend Developer',
  'Backend Developer', 'Data Analyst', 'Data Scientist', 'AI/ML Engineer', 'Software Engineer'
];

const TIER_META = {
  Beginner: { label: 'Beginner', badge: 'bg-mint-500 text-ink', desc: 'Solid first portfolio repos proving core fundamentals cleanly.' },
  Intermediate: { label: 'Intermediate / Medium', badge: 'bg-limepulse-400 text-ink', desc: 'Full-stack & data projects showing real APIs, auth, and schemas.' },
  Advanced: { label: 'Advanced', badge: 'bg-coral-500 text-white', desc: 'Ambitious production-grade systems that stand out in SDE interviews.' },
};

const ProjectsPage = () => {
  const [selectedRole, setSelectedRole] = useState('Full Stack Developer');
  const [recommendations, setRecommendations] = useState([]);
  const [savedTitles, setSavedTitles] = useState(new Set());
  const [expanded, setExpanded] = useState({});
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');

  useEffect(() => {
    const init = async () => {
      try {
        const [projRes, profRes] = await Promise.all([
          api.get('/projects'),
          api.get('/profile')
        ]);
        setSavedTitles(new Set((projRes.data || []).map(p => p.title.toLowerCase())));
        if (profRes.data?.career_interest) setSelectedRole(profRes.data.career_interest);
      } catch { /* ignore */ }
    };
    init();
  }, []);

  useEffect(() => {
    const fetchRecs = async () => {
      setLoading(true);
      try {
        const res = await api.get(`/resources/projects?role=${encodeURIComponent(selectedRole)}`);
        setRecommendations(res.data.recommendations || []);
      } finally {
        setLoading(false);
      }
    };
    fetchRecs();
  }, [selectedRole]);

  const handleAdopt = async (proj) => {
    try {
      await api.post('/projects', {
        title: proj.title,
        description: proj.description,
        primary_language: proj.primary_language || '',
        technologies: (proj.technologies || []).join(', '),
        status: 'In Progress'
      });
      setSavedTitles(prev => new Set([...prev, proj.title.toLowerCase()]));
      setMessage(`"${proj.title}" added to your public profile & Resume Builder!`);
      setTimeout(() => setMessage(''), 3500);
    } catch { /* ignore */ }
  };

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="studio-card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="studio-badge bg-coral-500 text-white"><FolderGit2 className="w-3 h-3" /> TIERED PORTFOLIO BLUEPRINTS</span>
          <h2 className="text-2xl font-display font-bold">Recommended Projects</h2>
          <p className="text-xs studio-muted max-w-2xl">
            Ambitious, practical ideas organized by <strong>Beginner</strong>, <strong>Intermediate/Medium</strong>, and <strong>Advanced</strong> — with a clear explanation of why building each helps your career.
          </p>
        </div>

        <select value={selectedRole} onChange={(e) => setSelectedRole(e.target.value)} className="studio-input !w-full md:!w-60 font-bold">
          {TARGET_ROLES.map(r => <option key={r} value={r}>{r}</option>)}
        </select>
      </div>

      {message && (
        <div className="p-3.5 rounded-xl bg-mint-100 text-mint-600 border-[1.5px] border-mint-500 text-xs font-bold flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{message}</span>
        </div>
      )}

      {loading ? (
        <div className="py-16 text-center text-xs font-mono studio-muted">Loading tiered projects...</div>
      ) : (
        <div className="space-y-8">
          {['Beginner', 'Intermediate', 'Advanced'].map((tier) => {
            const items = recommendations.filter(p => p.difficulty_level === tier);
            if (items.length === 0) return null;
            const meta = TIER_META[tier];
            return (
              <div key={tier} className="space-y-3">
                <div className="flex flex-wrap items-center gap-2.5">
                  <span className={`studio-badge px-3 py-1 ${meta.badge}`}>{meta.label}</span>
                  <span className="text-xs studio-muted">{meta.desc}</span>
                </div>

                <div className="grid grid-cols-1 gap-4">
                  {items.map((proj) => {
                    const isSaved = savedTitles.has(proj.title.toLowerCase());
                    const isOpen = !!expanded[proj.title];
                    return (
                      <div key={proj.title} className="studio-card p-6 space-y-3">
                        <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
                          <div className="space-y-1.5">
                            <div className="flex flex-wrap items-center gap-2">
                              <h3 className="font-display font-bold text-lg">{proj.title}</h3>
                              {proj.primary_language && (
                                <span className="studio-badge bg-[var(--bg-subtle)] text-[9px]">{proj.primary_language}</span>
                              )}
                            </div>
                            <p className="text-xs studio-muted leading-relaxed">{proj.description}</p>
                          </div>

                          <div className="flex items-center gap-2 shrink-0">
                            <button
                              onClick={() => handleAdopt(proj)}
                              disabled={isSaved}
                              className={`studio-btn px-3.5 py-2 text-xs ${isSaved ? 'bg-mint-500 text-ink' : 'bg-limepulse-400 text-ink'}`}
                            >
                              {isSaved ? <><CheckCircle2 className="w-3.5 h-3.5" /> Saved</> : <><Plus className="w-3.5 h-3.5" /> Adopt Project</>}
                            </button>
                            <button
                              onClick={() => setExpanded(prev => ({ ...prev, [proj.title]: !prev[proj.title] }))}
                              className="studio-btn bg-[var(--bg-subtle)] p-2"
                              title="Show implementation steps"
                            >
                              {isOpen ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                            </button>
                          </div>
                        </div>

                        {/* Why Building This Helps */}
                        {proj.why_it_helps && (
                          <div className="p-3.5 rounded-xl bg-limepulse-400/20 border-[1.5px] border-[var(--border-ink)]/25 text-xs flex items-start gap-2">
                            <Lightbulb className="w-4 h-4 text-coral-500 shrink-0 mt-0.5" />
                            <span><strong>Why building this helps:</strong> {proj.why_it_helps}</span>
                          </div>
                        )}

                        <div className="flex flex-wrap gap-1.5">
                          {(proj.technologies || []).map((t) => (
                            <span key={t} className="studio-badge bg-[var(--bg-subtle)] text-[10px]">{t}</span>
                          ))}
                        </div>

                        {isOpen && (
                          <div className="pt-4 border-t border-dashed border-[var(--border-ink)]/25 grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
                            <div className="p-3.5 rounded-xl studio-subtle space-y-1.5">
                              <span className="font-mono font-bold uppercase text-[10px]">Key Features</span>
                              <ul className="list-disc list-inside space-y-1">
                                {(proj.features || []).map((f, i) => <li key={i}>{f}</li>)}
                              </ul>
                            </div>
                            <div className="p-3.5 rounded-xl studio-subtle space-y-1.5">
                              <span className="font-mono font-bold uppercase text-[10px]">Implementation Steps</span>
                              <ol className="list-decimal list-inside space-y-1">
                                {(proj.implementation_steps || []).map((st, i) => <li key={i}>{st}</li>)}
                              </ol>
                            </div>
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default ProjectsPage;
