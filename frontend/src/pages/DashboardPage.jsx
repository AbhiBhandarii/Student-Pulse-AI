import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend
} from 'recharts';
import {
  Sparkles,
  CheckCircle2,
  AlertCircle,
  ArrowRight,
  FileCheck2,
  Milestone,
  Clock,
  Compass,
  FolderGit2,
  Users,
  Youtube,
  BookOpen,
  Plus,
  Trash2,
  Award,
  FileText,
  UserPlus,
  ExternalLink,
  X,
  GraduationCap
} from 'lucide-react';
import api from '../services/api';
import { useTheme } from '../context/ThemeContext';
import YouTubeModal from '../components/YouTubeModal';

const DashboardPage = () => {
  const { theme } = useTheme();
  const [data, setData] = useState(null);
  const [skillsHave, setSkillsHave] = useState([]);
  const [skillsWant, setSkillsWant] = useState([]);
  const [progressView, setProgressView] = useState('monthly');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [notice, setNotice] = useState('');
  const [youtubeSkill, setYoutubeSkill] = useState('');

  const [showHaveModal, setShowHaveModal] = useState(false);
  const [newHave, setNewHave] = useState({ skill_name: '', category: 'Programming', self_reported_level: 'Intermediate', learning_note: '', is_shareable: true });

  const [showWantModal, setShowWantModal] = useState(false);
  const [newWant, setNewWant] = useState({ skill_name: '', category: 'Computer Science', goal_note: '' });

  const fetchAll = async () => {
    setError('');
    try {
      const [dashRes, haveRes, wantRes] = await Promise.all([
        api.get('/dashboard/summary'),
        api.get('/skills/my-skills'),
        api.get('/skills/want-to-learn')
      ]);
      setData(dashRes.data);
      setSkillsHave(haveRes.data || []);
      setSkillsWant(wantRes.data || []);
    } catch {
      setError('Failed to load dashboard data. Ensure the backend server is running.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchAll();
  }, []);

  const flash = (msg) => {
    setNotice(msg);
    setTimeout(() => setNotice(''), 3200);
  };

  const handleAddHave = async (e) => {
    e.preventDefault();
    if (!newHave.skill_name.trim()) return;
    try {
      await api.post('/skills/my-skills', newHave);
      setShowHaveModal(false);
      setNewHave({ skill_name: '', category: 'Programming', self_reported_level: 'Intermediate', learning_note: '', is_shareable: true });
      fetchAll();
      flash('Added to Skills I Have!');
    } catch {
      setError('Failed to add skill.');
    }
  };

  const handleDeleteHave = async (id) => {
    await api.delete(`/skills/my-skills/${id}`);
    fetchAll();
  };

  const handleAddWant = async (e) => {
    e.preventDefault();
    if (!newWant.skill_name.trim()) return;
    try {
      await api.post('/skills/want-to-learn', newWant);
      setShowWantModal(false);
      setNewWant({ skill_name: '', category: 'Computer Science', goal_note: '' });
      fetchAll();
      flash('Added to Skills I Want to Learn & matched peers!');
    } catch {
      setError('Failed to add desired skill.');
    }
  };

  const handleDeleteWant = async (id) => {
    await api.delete(`/skills/want-to-learn/${id}`);
    fetchAll();
  };

  const handleConnectPeer = async (peerId, skillName) => {
    try {
      const res = await api.post(`/peers/${peerId}/connect`, { skill_context: skillName });
      flash(res.data?.message || 'Connection request sent!');
      fetchAll();
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not send connection request.');
    }
  };

  if (loading) {
    return (
      <div className="py-20 flex flex-col items-center gap-3">
        <div className="w-10 h-10 border-4 border-t-transparent rounded-full animate-spin" style={{ borderColor: 'var(--accent)', borderTopColor: 'transparent' }} />
        <p className="text-xs font-mono studio-muted">Loading your dashboard & peer matches...</p>
      </div>
    );
  }

  if (error && !data) {
    return (
      <div className="p-5 rounded-2xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold flex items-center gap-3">
        <AlertCircle className="w-5 h-5 shrink-0" />
        <span>{error}</span>
      </div>
    );
  }

  const chartData = progressView === 'monthly' ? (data.monthly_progress || []) : (data.yearly_progress || []);
  const tickColor = theme === 'dark' ? '#CBD5E1' : '#334155';
  const gridColor = theme === 'dark' ? 'rgba(255,255,255,0.1)' : 'rgba(17,19,24,0.12)';
  const tooltipStyle = {
    backgroundColor: theme === 'dark' ? '#131722' : '#FFFFFF',
    border: '1.5px solid #161922',
    borderRadius: '12px',
    color: theme === 'dark' ? '#F4F2EC' : '#111318',
    fontSize: '12px'
  };

  return (
    <div className="space-y-6 animate-fade-up">
      {notice && (
        <div className="p-3 rounded-xl bg-mint-100 text-mint-600 border-[1.5px] border-mint-500 text-xs font-bold flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4 shrink-0" />
          <span>{notice}</span>
        </div>
      )}
      {error && (
        <div className="p-3 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-bold flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Top Hero Hierarchy */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div className="lg:col-span-8 studio-card p-6 sm:p-7 bg-ink text-white dark:bg-ink-panel flex flex-col justify-between gap-4">
          <div className="space-y-2.5">
            <div className="flex flex-wrap items-center gap-2">
              <span className="studio-badge bg-limepulse-400 text-ink">
                <Compass className="w-3 h-3" /> {data.target_role}
              </span>
              {data.college_id ? (
                <span className="studio-badge bg-white/15 text-white border-white/30">
                  <GraduationCap className="w-3 h-3" /> {data.college_id}{data.department ? ` • ${data.department}` : ''}
                </span>
              ) : (
                <Link to="/profile" className="studio-badge bg-coral-500 text-white">SET COLLEGE &amp; BRANCH →</Link>
              )}
            </div>
            <h2 className="text-3xl font-display font-bold tracking-tight">
              Welcome back, {data.student_name.split(' ')[0]}
            </h2>
            <p className="text-xs text-slate-300 max-w-xl leading-relaxed">
              {data.recommended_next_action?.description}
            </p>
          </div>

          <div className="flex flex-wrap gap-2.5">
            <Link to={data.recommended_next_action?.action_url || '/assessments'} className="studio-btn bg-limepulse-400 text-ink px-4 py-2 text-xs">
              <span>{data.recommended_next_action?.action_text || 'Take Assessment'}</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </Link>
            <Link to="/resume" className="studio-btn bg-white text-ink px-4 py-2 text-xs">
              <FileText className="w-3.5 h-3.5" />
              <span>Resume &amp; ATS</span>
            </Link>
          </div>
        </div>

        {/* Career Readiness Tile */}
        <div className="lg:col-span-4 studio-card p-6 bg-limepulse-400 text-ink flex flex-col justify-between gap-4">
          <div className="flex items-center justify-between">
            <span className="studio-badge bg-ink text-limepulse-400">READINESS</span>
            <span className="font-mono text-xs font-bold">{data.certificates_earned} certs</span>
          </div>
          <div className="flex items-center gap-4">
            <span className="font-display font-bold text-5xl">{data.career_readiness_score}%</span>
            <div className="text-xs font-semibold space-y-0.5 leading-tight">
              <p>{data.verified_skills} verified skills</p>
              <p>{data.projects_count} projects built</p>
              <p>{data.connections_count} peer swaps</p>
            </div>
          </div>
          <div className="w-full h-3 rounded-full bg-ink/15 border-[1.5px] border-ink overflow-hidden">
            <div className="h-full bg-ink" style={{ width: `${data.career_readiness_score}%` }} />
          </div>
        </div>
      </div>

      {/* Quick Access Row */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3.5">
        {[
          { to: '/assessments', label: '50-Q Assessments', sub: `${data.assessments_completed} taken`, icon: FileCheck2, bg: 'bg-iris-500 text-white' },
          { to: '/analysis', label: 'AI Skill Gap', sub: '10-Q Hard Check', icon: Sparkles, bg: 'bg-cobalt-500 text-white' },
          { to: '/roadmap', label: 'Skill Roadmaps', sub: `${data.roadmap_progress_percentage}% done`, icon: Milestone, bg: 'bg-mint-500 text-ink' },
          { to: '/projects', label: 'Project Ideas', sub: '3 Difficulty Tiers', icon: FolderGit2, bg: 'bg-coral-500 text-white' },
        ].map((q) => {
          const Icon = q.icon;
          return (
            <Link key={q.to} to={q.to} className="studio-card studio-card-hover p-4 flex items-center gap-3">
              <div className={`w-10 h-10 rounded-xl border-[1.5px] border-ink flex items-center justify-center shrink-0 ${q.bg}`}>
                <Icon className="w-5 h-5" />
              </div>
              <div className="min-w-0">
                <p className="font-display font-bold text-xs truncate">{q.label}</p>
                <p className="text-[11px] font-mono studio-muted truncate">{q.sub}</p>
              </div>
            </Link>
          );
        })}
      </div>

      {/* Monthly & Yearly Progress Bar Chart + Skills Overview Progress Bars */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
        <div className="lg:col-span-7 studio-card p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h3 className="font-display font-bold text-base">
                {progressView === 'monthly' ? 'Monthly Progress' : 'Yearly Progress'}
              </h3>
              <p className="text-xs studio-muted">
                Aggregated directly from saved assessments, projects, skills, and roadmap milestones.
              </p>
            </div>
            <div className="inline-flex gap-1.5">
              <button
                onClick={() => setProgressView('monthly')}
                className={`studio-btn px-3 py-1 text-xs ${progressView === 'monthly' ? 'studio-btn-accent' : 'bg-[var(--bg-subtle)]'}`}
              >
                Monthly
              </button>
              <button
                onClick={() => setProgressView('yearly')}
                className={`studio-btn px-3 py-1 text-xs ${progressView === 'yearly' ? 'studio-btn-accent' : 'bg-[var(--bg-subtle)]'}`}
              >
                Yearly
              </button>
            </div>
          </div>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData} margin={{ top: 8, right: 8, left: -16, bottom: 0 }}>
                <CartesianGrid strokeDasharray="3 3" stroke={gridColor} />
                <XAxis dataKey="label" tick={{ fill: tickColor, fontSize: 11 }} />
                <YAxis allowDecimals={false} tick={{ fill: tickColor, fontSize: 11 }} />
                <Tooltip contentStyle={tooltipStyle} />
                <Legend wrapperStyle={{ fontSize: 11 }} />
                <Bar dataKey="activities" name="Total Activities" fill="#2B4BFF" radius={[6, 6, 0, 0]} />
                <Bar dataKey="assessments" name="Assessments" fill="#7B4DFF" radius={[6, 6, 0, 0]} />
                <Bar dataKey="projects" name="Projects" fill="#00B894" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Skills Overview Horizontal Progress Bars */}
        <div className="lg:col-span-5 studio-card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="font-display font-bold text-base">Skills Overview</h3>
              <p className="text-xs studio-muted">Self-reported vs verified test score</p>
            </div>
            <Link to="/analysis" className="studio-badge bg-[var(--bg-subtle)] hover:bg-limepulse-400 hover:text-ink">
              Verify →
            </Link>
          </div>

          {(!data.skills_overview || data.skills_overview.length === 0) ? (
            <p className="text-xs studio-muted py-12 text-center">Add skills below to see progress bars.</p>
          ) : (
            <div className="space-y-3 max-h-64 overflow-y-auto pr-1">
              {data.skills_overview.slice(0, 8).map((sk) => (
                <div key={sk.skill} className="space-y-1">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold flex items-center gap-1.5">
                      {sk.skill}
                      {sk.mastery_verified && <Award className="w-3.5 h-3.5 text-mint-500" title="Hard Mastery Verified" />}
                    </span>
                    <span className="font-mono text-[10px] studio-muted">
                      Self: {sk.level_label} • Test: {sk.verified > 0 ? `${sk.verified}%` : '—'}
                    </span>
                  </div>
                  <div className="w-full h-2.5 rounded-full studio-subtle overflow-hidden relative">
                    <div className="h-full bg-cobalt-500/45 absolute left-0 top-0" style={{ width: `${sk.self_reported}%` }} />
                    {sk.verified > 0 && (
                      <div className="h-full bg-mint-500 absolute left-0 top-0" style={{ width: `${sk.verified}%` }} />
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* INTEGRATED MY SKILLS & PEER SKILL-SWAP MODULE (2 clear rows) */}
      <section id="my-skills" className="studio-card p-6 space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b-[1.5px] border-[var(--border-ink)]/15 pb-4">
          <div>
            <span className="studio-badge bg-limepulse-400 text-ink mb-1">
              <Users className="w-3 h-3" /> INTEGRATED MY SKILLS &amp; PEER SWAP
            </span>
            <h2 className="text-xl font-display font-bold">My Skills</h2>
            <p className="text-xs studio-muted">
              Same-college &amp; same-department matching ({data.college_id || 'link college'} • {data.department || 'set branch'}).
            </p>
          </div>
          <div className="flex flex-wrap gap-2">
            <button onClick={() => setShowHaveModal(true)} className="studio-btn bg-mint-500 text-ink px-3.5 py-2 text-xs">
              <Plus className="w-3.5 h-3.5" /> Add Skill I Have
            </button>
            <button onClick={() => setShowWantModal(true)} className="studio-btn bg-coral-500 text-white px-3.5 py-2 text-xs">
              <Plus className="w-3.5 h-3.5" /> Add Skill to Learn
            </button>
          </div>
        </div>

        {/* ROW 1: SKILLS I HAVE */}
        <div className="space-y-3">
          <h3 className="font-display font-bold text-sm uppercase tracking-wider flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-mint-500 inline-block" />
            Skills I Have ({skillsHave.length})
          </h3>
          {skillsHave.length === 0 ? (
            <p className="text-xs studio-muted p-4 rounded-xl studio-subtle">No skills listed yet — add what you know so classmates can match with you.</p>
          ) : (
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3">
              {skillsHave.map((s) => (
                <div key={s.id} className="p-3.5 studio-card-soft flex items-start justify-between gap-2">
                  <div className="space-y-1">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <span className="font-bold text-xs">{s.skill_name}</span>
                      <span className="studio-badge bg-[var(--bg-subtle)] text-[9px]">{s.self_reported_level}</span>
                    </div>
                    <div className="text-[10px] font-mono studio-muted">
                      {s.assessment_score !== null ? (
                        <span className="text-mint-600 dark:text-mint-500 font-bold">Verified {s.assessment_score}%</span>
                      ) : (
                        'Self-reported'
                      )}
                      {s.is_shareable ? ' • Visible to peers' : ' • Private'}
                    </div>
                    {s.learning_note && <p className="text-[11px] studio-muted">{s.learning_note}</p>}
                  </div>
                  <button onClick={() => handleDeleteHave(s.id)} className="studio-muted hover:text-coral-500 p-1" title="Remove">
                    <Trash2 className="w-3.5 h-3.5" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* ROW 2: SKILLS I WANT TO LEARN (+ Docs + YouTube + Matching Peers from Same College/Dept) */}
        <div className="space-y-3 pt-4 border-t-[1.5px] border-[var(--border-ink)]/15">
          <h3 className="font-display font-bold text-sm uppercase tracking-wider flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-coral-500 inline-block" />
            Skills I Want to Learn ({skillsWant.length})
          </h3>
          {skillsWant.length === 0 ? (
            <p className="text-xs studio-muted p-4 rounded-xl studio-subtle">
              Add a skill you want to learn (e.g. <strong>Java</strong>, <strong>Operating Systems</strong>, <strong>React.js</strong>) to get Docs, YouTube playlists, and matching peers from your college &amp; department!
            </p>
          ) : (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {skillsWant.map((ws) => (
                <div key={ws.id} className="p-4 studio-card-soft space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h4 className="font-display font-bold text-base">{ws.skill_name}</h4>
                      {ws.goal_note && <p className="text-[11px] studio-muted">{ws.goal_note}</p>}
                    </div>
                    <button onClick={() => handleDeleteWant(ws.id)} className="studio-muted hover:text-coral-500 p-1">
                      <Trash2 className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  {/* Quick Docs & YouTube Links */}
                  <div className="flex flex-wrap gap-2">
                    {ws.docs?.url && (
                      <a href={ws.docs.url} target="_blank" rel="noreferrer" className="studio-badge bg-[var(--bg-subtle)] hover:bg-limepulse-400 hover:text-ink">
                        <BookOpen className="w-3 h-3" /> Docs <ExternalLink className="w-2.5 h-2.5" />
                      </a>
                    )}
                    <button onClick={() => setYoutubeSkill(ws.skill_name)} className="studio-badge bg-coral-500 text-white cursor-pointer">
                      <Youtube className="w-3 h-3" /> YouTube Playlists
                    </button>
                    <Link to={`/roadmap?skill=${encodeURIComponent(ws.skill_name)}`} className="studio-badge bg-cobalt-500 text-white">
                      <Milestone className="w-3 h-3" /> Roadmap
                    </Link>
                  </div>

                  {/* Same College & Department Matching Peers */}
                  <div className="pt-2 border-t border-dashed border-[var(--border-ink)]/20 space-y-2">
                    <span className="text-[10px] font-mono uppercase studio-muted font-bold block">
                      Matching Peers (Same College &amp; Dept): {ws.matching_peers?.length || 0}
                    </span>
                    {!ws.matching_peers || ws.matching_peers.length === 0 ? (
                      <p className="text-[11px] studio-muted italic">No classmate in your department has shared {ws.skill_name} yet.</p>
                    ) : (
                      <div className="space-y-2">
                        {ws.matching_peers.map((peer) => (
                          <div key={peer.user_id} className="p-2.5 rounded-xl bg-[var(--bg-subtle)] flex flex-wrap items-center justify-between gap-2 text-xs">
                            <div>
                              <Link to={`/peers/${peer.user_id}`} className="font-bold studio-accent-text hover:underline">
                                {peer.name}
                              </Link>
                              <span className="text-[10px] font-mono studio-muted block">
                                {peer.department} • Knows {peer.skill_name} ({peer.level})
                                {peer.assessment_score ? ` • ${peer.assessment_score}% verified` : ''}
                              </span>
                            </div>
                            <div className="flex items-center gap-1.5">
                              <Link to={`/peers/${peer.user_id}`} className="studio-badge bg-[var(--bg-surface)]">Profile</Link>
                              {peer.connection_status ? (
                                <span className="studio-badge bg-mint-500 text-ink">{peer.connection_status}</span>
                              ) : (
                                <button
                                  onClick={() => handleConnectPeer(peer.user_id, ws.skill_name)}
                                  className="studio-badge bg-limepulse-400 text-ink cursor-pointer"
                                >
                                  <UserPlus className="w-3 h-3" /> Connect
                                </button>
                              )}
                            </div>
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      {/* Recent Activity */}
      <div className="studio-card p-6 space-y-3">
        <h3 className="font-display font-bold text-base flex items-center gap-2">
          <Clock className="w-4 h-4 studio-accent-text" /> Recent Activity
        </h3>
        {data.recent_activities?.length === 0 ? (
          <p className="text-xs studio-muted">No recent logs yet.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
            {data.recent_activities.slice(0, 6).map((act) => (
              <div key={act.id} className="p-3 rounded-xl studio-subtle text-xs">
                <div className="flex items-center justify-between mb-0.5">
                  <span className="font-mono font-bold text-[10px] uppercase studio-accent-text">{act.activity_type}</span>
                  <span className="font-mono text-[10px] studio-muted">{new Date(act.created_at).toLocaleDateString()}</span>
                </div>
                <p>{act.description}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Add Skill I Have Modal */}
      {showHaveModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4" onClick={() => setShowHaveModal(false)}>
          <div className="studio-card max-w-md w-full p-6 space-y-4" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between">
              <h3 className="font-display font-bold text-lg">Add Skill I Have</h3>
              <button onClick={() => setShowHaveModal(false)} className="p-1.5 rounded-lg studio-subtle"><X className="w-4 h-4" /></button>
            </div>
            <form onSubmit={handleAddHave} className="space-y-3">
              <input type="text" required placeholder="e.g. Core Java, Operating Systems, React.js" value={newHave.skill_name} onChange={(e) => setNewHave({ ...newHave, skill_name: e.target.value })} className="studio-input" />
              <select value={newHave.self_reported_level} onChange={(e) => setNewHave({ ...newHave, self_reported_level: e.target.value })} className="studio-input">
                <option value="Beginner">Beginner</option>
                <option value="Intermediate">Intermediate</option>
                <option value="Advanced">Advanced</option>
              </select>
              <input type="text" placeholder="Short tip / how you can help peers" value={newHave.learning_note} onChange={(e) => setNewHave({ ...newHave, learning_note: e.target.value })} className="studio-input" />
              <label className="flex items-center gap-2 text-xs font-medium">
                <input type="checkbox" checked={newHave.is_shareable} onChange={(e) => setNewHave({ ...newHave, is_shareable: e.target.checked })} />
                <span>Allow peers in my college &amp; department to see &amp; connect</span>
              </label>
              <button type="submit" className="studio-btn bg-mint-500 text-ink w-full py-2 text-xs">Save Skill</button>
            </form>
          </div>
        </div>
      )}

      {/* Add Skill I Want to Learn Modal */}
      {showWantModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4" onClick={() => setShowWantModal(false)}>
          <div className="studio-card max-w-md w-full p-6 space-y-4" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between">
              <h3 className="font-display font-bold text-lg">Add Skill I Want to Learn</h3>
              <button onClick={() => setShowWantModal(false)} className="p-1.5 rounded-lg studio-subtle"><X className="w-4 h-4" /></button>
            </div>
            <form onSubmit={handleAddWant} className="space-y-3">
              <input type="text" required placeholder="e.g. Java, Operating Systems, Computer Networks" value={newWant.skill_name} onChange={(e) => setNewWant({ ...newWant, skill_name: e.target.value })} className="studio-input" />
              <input type="text" placeholder="Goal note (e.g. Preparing for mid-sems & interviews)" value={newWant.goal_note} onChange={(e) => setNewWant({ ...newWant, goal_note: e.target.value })} className="studio-input" />
              <button type="submit" className="studio-btn bg-coral-500 text-white w-full py-2 text-xs">Add &amp; Match Peers</button>
            </form>
          </div>
        </div>
      )}

      <YouTubeModal skillName={youtubeSkill} onClose={() => setYoutubeSkill('')} />
    </div>
  );
};

export default DashboardPage;
