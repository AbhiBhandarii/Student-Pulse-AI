import React, { useState, useEffect } from 'react';
import {
  FileText,
  Printer,
  Save,
  Upload,
  Sparkles,
  CheckCircle2,
  XCircle,
  Plus,
  Trash2,
  AlertCircle
} from 'lucide-react';
import api from '../services/api';

const TARGET_ROLES = [
  'Software Engineer', 'Java Developer', 'Python Developer', 'Full Stack Developer',
  'Frontend Developer', 'Backend Developer', 'Data Analyst', 'Data Scientist', 'AI/ML Engineer'
];

const ResumePage = () => {
  const [activeTab, setActiveTab] = useState('builder');
  const [resumeData, setResumeData] = useState(null);
  const [extras, setExtras] = useState({
    masters_degree: '',
    cgpa: '',
    linkedin_url: '',
    github_profile: '',
    achievements: '',
    experience: []
  });
  const [loading, setLoading] = useState(true);
  const [msg, setMsg] = useState('');
  const [error, setError] = useState('');

  // ATS Checker state
  const [atsRole, setAtsRole] = useState('Software Engineer');
  const [atsText, setAtsText] = useState('');
  const [atsJD, setAtsJD] = useState('');
  const [atsFile, setAtsFile] = useState(null);
  const [atsResult, setAtsResult] = useState(null);
  const [checking, setChecking] = useState(false);

  const loadData = async () => {
    try {
      const res = await api.get('/resume/data');
      setResumeData(res.data);
      setExtras({
        masters_degree: res.data.masters_degree || '',
        cgpa: res.data.cgpa || '',
        linkedin_url: res.data.linkedin_url || '',
        github_profile: res.data.github_profile || '',
        achievements: res.data.achievements || '',
        experience: res.data.experience || []
      });
      if (res.data.career_interest) setAtsRole(res.data.career_interest);
    } catch {
      setError('Could not load resume profile data.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleSaveExtras = async () => {
    setError('');
    try {
      await api.put('/resume/extras', extras);
      setMsg('Resume details saved! Preview updated.');
      setTimeout(() => setMsg(''), 3000);
      loadData();
    } catch {
      setError('Failed to save resume extras.');
    }
  };

  const addExperienceRow = () => {
    setExtras(prev => ({
      ...prev,
      experience: [...prev.experience, { role: '', company: '', duration: '', highlights: '' }]
    }));
  };

  const updateExperience = (idx, key, val) => {
    setExtras(prev => ({
      ...prev,
      experience: prev.experience.map((row, i) => (i === idx ? { ...row, [key]: val } : row))
    }));
  };

  const removeExperience = (idx) => {
    setExtras(prev => ({
      ...prev,
      experience: prev.experience.filter((_, i) => i !== idx)
    }));
  };

  const handleAutoPopulateATS = () => {
    if (!resumeData) return;
    const lines = [
      resumeData.name,
      `${resumeData.email} | ${resumeData.phone} | ${extras.github_profile} | ${extras.linkedin_url}`,
      `Education: ${resumeData.degree} ${extras.masters_degree ? `| ${extras.masters_degree}` : ''}, ${resumeData.college} (${resumeData.graduation_year}) ${extras.cgpa ? `CGPA: ${extras.cgpa}` : ''}`,
      `Skills: ${(resumeData.skills || []).map(s => s.skill_name).join(', ')}`,
      'Projects:',
      ...(resumeData.projects || []).map(p => `- ${p.title} (${p.primary_language || p.technologies}): ${p.description} ${p.github_url}`),
      'Experience:',
      ...(extras.experience || []).map(ex => `- ${ex.role} at ${ex.company} (${ex.duration}): ${ex.highlights}`),
      'Certifications:',
      ...(resumeData.certifications || []).map(c => `- ${c.title} - ${c.issuing_organization}`),
      extras.achievements ? `Achievements: ${extras.achievements}` : ''
    ].filter(Boolean).join('\n');
    setAtsText(lines);
    setActiveTab('ats');
  };

  const handleRunATS = async (e) => {
    e.preventDefault();
    setError('');
    setChecking(true);
    try {
      let res;
      if (atsFile) {
        const fd = new FormData();
        fd.append('file', atsFile);
        fd.append('target_role', atsRole);
        fd.append('job_description', atsJD);
        res = await api.post('/resume/ats-upload', fd, {
          headers: { 'Content-Type': 'multipart/form-data' }
        });
      } else {
        res = await api.post('/resume/ats-check', {
          resume_text: atsText,
          target_role: atsRole,
          job_description: atsJD
        });
      }
      setAtsResult(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'ATS check failed. Paste text or upload a .txt / .pdf resume.');
    } finally {
      setChecking(false);
    }
  };

  if (loading) {
    return <div className="py-20 text-center text-xs font-mono studio-muted">Loading Resume Studio...</div>;
  }

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="no-print studio-card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="studio-badge bg-coral-500 text-white"><FileText className="w-3 h-3" /> AUTO-BUILDER &amp; ATS SCORER</span>
          <h2 className="text-2xl font-display font-bold">Resume Builder &amp; ATS Checker</h2>
          <p className="text-xs studio-muted max-w-2xl">
            Auto-populated from your StudentPulse profile, skills, projects, and certificates. Add your Master&apos;s degree or internships, print to PDF, or audit any existing resume for ATS readiness.
          </p>
        </div>

        <div className="inline-flex gap-2 shrink-0">
          <button onClick={() => setActiveTab('builder')} className={`studio-btn px-4 py-2 text-xs ${activeTab === 'builder' ? 'studio-btn-accent' : 'bg-[var(--bg-subtle)]'}`}>
            Resume Builder
          </button>
          <button onClick={() => setActiveTab('ats')} className={`studio-btn px-4 py-2 text-xs ${activeTab === 'ats' ? 'studio-btn-accent' : 'bg-[var(--bg-subtle)]'}`}>
            ATS Checker
          </button>
        </div>
      </div>

      {msg && <div className="no-print p-3 rounded-xl bg-mint-100 text-mint-600 border-[1.5px] border-mint-500 text-xs font-bold">{msg}</div>}
      {error && (
        <div className="no-print p-3 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-bold flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" /> <span>{error}</span>
        </div>
      )}

      {activeTab === 'builder' ? (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* Left Form */}
          <div className="no-print lg:col-span-5 studio-card p-5 space-y-4">
            <h3 className="font-display font-bold text-base">Additional Resume Details</h3>
            <div className="space-y-3 text-xs">
              <div>
                <label className="font-bold block mb-1">Master&apos;s / PG Degree (Optional)</label>
                <input type="text" placeholder="e.g. MCA / M.Tech AI (KIET, 2026)" value={extras.masters_degree} onChange={(e) => setExtras({ ...extras, masters_degree: e.target.value })} className="studio-input" />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="font-bold block mb-1">CGPA / Percentage</label>
                  <input type="text" placeholder="e.g. 8.6 CGPA" value={extras.cgpa} onChange={(e) => setExtras({ ...extras, cgpa: e.target.value })} className="studio-input" />
                </div>
                <div>
                  <label className="font-bold block mb-1">GitHub URL</label>
                  <input type="url" placeholder="https://github.com/..." value={extras.github_profile} onChange={(e) => setExtras({ ...extras, github_profile: e.target.value })} className="studio-input" />
                </div>
              </div>
              <div>
                <label className="font-bold block mb-1">LinkedIn URL</label>
                <input type="url" placeholder="https://linkedin.com/in/..." value={extras.linkedin_url} onChange={(e) => setExtras({ ...extras, linkedin_url: e.target.value })} className="studio-input" />
              </div>
              <div>
                <div className="flex items-center justify-between mb-1">
                  <label className="font-bold">Work / Internship Experience</label>
                  <button type="button" onClick={addExperienceRow} className="studio-badge bg-limepulse-400 text-ink cursor-pointer">
                    <Plus className="w-3 h-3" /> Add
                  </button>
                </div>
                <div className="space-y-2.5">
                  {extras.experience.map((ex, i) => (
                    <div key={i} className="p-3 rounded-xl studio-subtle space-y-2">
                      <div className="flex justify-between gap-2">
                        <input type="text" placeholder="Role (e.g. Backend Intern)" value={ex.role} onChange={(e) => updateExperience(i, 'role', e.target.value)} className="studio-input py-1.5" />
                        <button type="button" onClick={() => removeExperience(i)} className="studio-muted hover:text-coral-500"><Trash2 className="w-4 h-4" /></button>
                      </div>
                      <div className="grid grid-cols-2 gap-2">
                        <input type="text" placeholder="Company" value={ex.company} onChange={(e) => updateExperience(i, 'company', e.target.value)} className="studio-input py-1.5" />
                        <input type="text" placeholder="Duration (e.g. Summer 2026)" value={ex.duration} onChange={(e) => updateExperience(i, 'duration', e.target.value)} className="studio-input py-1.5" />
                      </div>
                      <textarea rows={2} placeholder="Impact bullets (use numbers & action verbs!)" value={ex.highlights} onChange={(e) => updateExperience(i, 'highlights', e.target.value)} className="studio-input py-1.5" />
                    </div>
                  ))}
                </div>
              </div>
              <div>
                <label className="font-bold block mb-1">Achievements / Hackathons</label>
                <textarea rows={2} placeholder="e.g. Finalist at Smart India Hackathon, 400+ DSA problems solved" value={extras.achievements} onChange={(e) => setExtras({ ...extras, achievements: e.target.value })} className="studio-input" />
              </div>
            </div>

            <div className="flex flex-wrap gap-2">
              <button onClick={handleSaveExtras} className="studio-btn studio-btn-accent flex-1 py-2 text-xs">
                <Save className="w-3.5 h-3.5" /> Save Details
              </button>
              <button onClick={handleAutoPopulateATS} className="studio-btn bg-limepulse-400 text-ink px-3 py-2 text-xs">
                <Sparkles className="w-3.5 h-3.5" /> Check ATS
              </button>
            </div>
            <button onClick={() => window.print()} className="studio-btn bg-[var(--bg-subtle)] w-full py-2 text-xs">
              <Printer className="w-3.5 h-3.5" /> Print / Save as PDF
            </button>
          </div>

          {/* Right Live Printable Resume Preview */}
          <div className="lg:col-span-7 print-surface bg-white text-[#111318] border-[1.5px] border-[#161922] rounded-2xl shadow-[4px_4px_0px_var(--shadow-ink)] p-7 sm:p-9 space-y-5 text-xs leading-relaxed">
            <div className="border-b-2 border-[#111318] pb-3 text-center space-y-1">
              <h2 className="text-2xl font-display font-bold tracking-tight uppercase">{resumeData?.name}</h2>
              <p className="text-[11px] text-slate-600 font-mono">
                {[resumeData?.email, resumeData?.phone, extras.github_profile, extras.linkedin_url].filter(Boolean).join(' • ')}
              </p>
            </div>

            {resumeData?.bio && (
              <div>
                <h4 className="font-display font-bold uppercase tracking-wider text-[11px] border-b border-slate-300 pb-0.5 mb-1">Summary</h4>
                <p>{resumeData.bio}</p>
              </div>
            )}

            <div>
              <h4 className="font-display font-bold uppercase tracking-wider text-[11px] border-b border-slate-300 pb-0.5 mb-1.5">Education</h4>
              <div className="space-y-1">
                {extras.masters_degree && <p><strong>{extras.masters_degree}</strong> — {resumeData?.college}</p>}
                <p>
                  <strong>{resumeData?.degree || 'Undergraduate Degree'}</strong> ({resumeData?.department || 'CS'}) — {resumeData?.college}
                  {' '}| Class of {resumeData?.graduation_year} {extras.cgpa ? `| ${extras.cgpa}` : ''}
                </p>
              </div>
            </div>

            {resumeData?.skills?.length > 0 && (
              <div>
                <h4 className="font-display font-bold uppercase tracking-wider text-[11px] border-b border-slate-300 pb-0.5 mb-1.5">Technical Skills</h4>
                <p>{resumeData.skills.map(s => `${s.skill_name}${s.assessment_score ? ` (${s.assessment_score}%)` : ''}`).join(' • ')}</p>
              </div>
            )}

            {extras.experience?.length > 0 && (
              <div>
                <h4 className="font-display font-bold uppercase tracking-wider text-[11px] border-b border-slate-300 pb-0.5 mb-1.5">Experience &amp; Internships</h4>
                <div className="space-y-2">
                  {extras.experience.map((ex, i) => (
                    <div key={i}>
                      <p className="flex justify-between"><strong>{ex.role} — {ex.company}</strong><span className="font-mono text-[10px]">{ex.duration}</span></p>
                      <p className="text-slate-700">{ex.highlights}</p>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {resumeData?.projects?.length > 0 && (
              <div>
                <h4 className="font-display font-bold uppercase tracking-wider text-[11px] border-b border-slate-300 pb-0.5 mb-1.5">Projects</h4>
                <div className="space-y-2">
                  {resumeData.projects.map((p) => (
                    <div key={p.id}>
                      <p className="flex justify-between flex-wrap gap-1">
                        <strong>{p.title} {p.primary_language ? `[${p.primary_language}]` : ''}</strong>
                        <span className="font-mono text-[10px] text-slate-600">{p.technologies}</span>
                      </p>
                      <p className="text-slate-700">{p.description}</p>
                      {p.github_url && <p className="font-mono text-[10px] text-blue-700">{p.github_url}</p>}
                    </div>
                  ))}
                </div>
              </div>
            )}

            {resumeData?.certifications?.length > 0 && (
              <div>
                <h4 className="font-display font-bold uppercase tracking-wider text-[11px] border-b border-slate-300 pb-0.5 mb-1.5">Certifications</h4>
                <ul className="list-disc list-inside space-y-0.5">
                  {resumeData.certifications.map((c, i) => (
                    <li key={i}><strong>{c.title}</strong> — {c.issuing_organization} {c.completion_date ? `(${c.completion_date})` : ''}</li>
                  ))}
                </ul>
              </div>
            )}

            {extras.achievements && (
              <div>
                <h4 className="font-display font-bold uppercase tracking-wider text-[11px] border-b border-slate-300 pb-0.5 mb-1">Achievements</h4>
                <p>{extras.achievements}</p>
              </div>
            )}
          </div>
        </div>
      ) : (
        /* ATS Checker Tab */
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          <form onSubmit={handleRunATS} className="lg:col-span-6 studio-card p-6 space-y-4">
            <h3 className="font-display font-bold text-lg">Upload or Paste Existing Resume</h3>
            <div>
              <label className="block text-xs font-bold mb-1">Target Role</label>
              <select value={atsRole} onChange={(e) => setAtsRole(e.target.value)} className="studio-input">
                {TARGET_ROLES.map(r => <option key={r} value={r}>{r}</option>)}
              </select>
            </div>
            <div>
              <label className="block text-xs font-bold mb-1">Upload Resume (.txt, .md, or .pdf)</label>
              <label className="studio-card-soft p-3 flex items-center justify-between gap-2 cursor-pointer text-xs hover:bg-[var(--bg-subtle)]">
                <span className="inline-flex items-center gap-2">
                  <Upload className="w-4 h-4 studio-accent-text" />
                  {atsFile ? atsFile.name : 'Choose resume file (optional)'}
                </span>
                <input type="file" accept=".txt,.md,.pdf" className="hidden" onChange={(e) => setAtsFile(e.target.files?.[0] || null)} />
                {atsFile && <button type="button" onClick={(e) => { e.preventDefault(); setAtsFile(null); }} className="text-coral-500 font-bold">Clear</button>}
              </label>
            </div>
            <div>
              <label className="block text-xs font-bold mb-1">Or Paste Resume Text</label>
              <textarea rows={7} value={atsText} onChange={(e) => setAtsText(e.target.value)} placeholder="Paste your resume text here..." className="studio-input font-mono text-[11px]" />
            </div>
            <div>
              <label className="block text-xs font-bold mb-1">Job Description (Optional — improves keyword match)</label>
              <textarea rows={3} value={atsJD} onChange={(e) => setAtsJD(e.target.value)} placeholder="Paste a target job description..." className="studio-input text-xs" />
            </div>
            <button type="submit" disabled={checking || (!atsFile && atsText.trim().length < 20)} className="studio-btn bg-limepulse-400 text-ink w-full py-2.5 text-xs">
              <Sparkles className="w-4 h-4" /> {checking ? 'Auditing ATS...' : 'Run ATS Score Check'}
            </button>
          </form>

          <div className="lg:col-span-6 space-y-4">
            {!atsResult ? (
              <div className="studio-card p-10 text-center space-y-2 text-xs studio-muted">
                <FileText className="w-10 h-10 mx-auto opacity-50" />
                <p className="font-bold text-[var(--ink)]">Ready to score your resume</p>
                <p>Checks contact signals, ATS sections, keyword coverage, action verbs, quantified impact, and ideal length.</p>
              </div>
            ) : (
              <div className="studio-card p-6 space-y-4">
                <div className="flex items-center justify-between gap-4">
                  <div>
                    <span className="studio-badge bg-[var(--bg-subtle)] mb-1">{atsResult.band}</span>
                    <h3 className="font-display font-bold text-xl">ATS Compatibility Score</h3>
                    <p className="text-[11px] font-mono studio-muted">{atsResult.word_count} words • {atsResult.target_role}</p>
                  </div>
                  <div className={`w-20 h-20 rounded-2xl border-[2px] border-ink flex items-center justify-center font-display font-bold text-2xl shrink-0 ${
                    atsResult.ats_score >= 80 ? 'bg-mint-500 text-ink' : atsResult.ats_score >= 60 ? 'bg-limepulse-400 text-ink' : 'bg-coral-500 text-white'
                  }`}>
                    {Math.round(atsResult.ats_score)}
                  </div>
                </div>

                {/* Section Checklist */}
                <div className="flex flex-wrap gap-1.5">
                  {Object.entries(atsResult.section_checks || {}).map(([sec, ok]) => (
                    <span key={sec} className={`studio-badge text-[9px] ${ok ? 'bg-mint-500 text-ink' : 'bg-coral-100 text-coral-600 border-coral-500'}`}>
                      {ok ? <CheckCircle2 className="w-3 h-3" /> : <XCircle className="w-3 h-3" />} {sec}
                    </span>
                  ))}
                </div>

                {/* Matched vs Missing Keywords */}
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs">
                  <div className="p-3 rounded-xl studio-subtle space-y-1.5">
                    <span className="font-mono font-bold uppercase text-[10px] text-mint-600">Matched Keywords</span>
                    <div className="flex flex-wrap gap-1">
                      {atsResult.matched_keywords?.map(k => <span key={k} className="studio-badge bg-mint-500 text-ink text-[9px]">{k}</span>)}
                    </div>
                  </div>
                  <div className="p-3 rounded-xl studio-subtle space-y-1.5">
                    <span className="font-mono font-bold uppercase text-[10px] text-coral-500">Missing Keywords</span>
                    <div className="flex flex-wrap gap-1">
                      {atsResult.missing_keywords?.length ? atsResult.missing_keywords.slice(0, 10).map(k => <span key={k} className="studio-badge bg-coral-100 text-coral-600 border-coral-500 text-[9px]">{k}</span>) : <span className="text-[11px] studio-muted">None!</span>}
                    </div>
                  </div>
                </div>

                {/* Suggestions */}
                <div className="p-4 rounded-xl bg-limepulse-400/20 border-[1.5px] border-ink/20 space-y-1.5 text-xs">
                  <span className="font-mono font-bold uppercase text-[10px]">Improvement Suggestions</span>
                  <ul className="list-disc list-inside space-y-1">
                    {(atsResult.suggestions || []).map((s, i) => <li key={i}>{s}</li>)}
                  </ul>
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default ResumePage;
