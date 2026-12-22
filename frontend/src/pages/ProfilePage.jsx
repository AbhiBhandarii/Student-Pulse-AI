import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  User,
  Award,
  Plus,
  Trash2,
  ExternalLink,
  Edit2,
  Save,
  CheckCircle2,
  AlertCircle,
  FolderGit2,
  Users,
  X
} from 'lucide-react';
import api from '../services/api';
import CollegeAutocomplete from '../components/CollegeAutocomplete';
import { useAuth } from '../context/AuthContext';

const TARGET_ROLES = [
  'Java Developer', 'Python Developer', 'Full Stack Developer', 'Frontend Developer',
  'Backend Developer', 'Data Analyst', 'Data Scientist', 'AI/ML Engineer', 'Software Engineer'
];

const DEPARTMENTS = [
  'CSE', 'IT', 'MCA', 'BCA', 'ECE', 'EEE', 'Mechanical', 'Civil', 'Data Science', 'AI & ML', 'Cybersecurity', 'Other'
];

const ProfilePage = () => {
  const { user } = useAuth();
  const [profile, setProfile] = useState(null);
  const [projects, setProjects] = useState([]);
  const [certs, setCerts] = useState([]);
  const [connections, setConnections] = useState([]);
  const [loading, setLoading] = useState(true);
  const [isEditingProfile, setIsEditingProfile] = useState(false);
  const [editForm, setEditForm] = useState({});
  const [message, setMessage] = useState({ type: '', text: '' });

  const [showProjectModal, setShowProjectModal] = useState(false);
  const [newProject, setNewProject] = useState({ title: '', description: '', primary_language: '', technologies: '', github_url: '', live_url: '', status: 'Completed' });

  const [showCertModal, setShowCertModal] = useState(false);
  const [newCert, setNewCert] = useState({ title: '', issuing_organization: '', completion_date: '', credential_url: '' });

  const flash = (type, text) => {
    setMessage({ type, text });
    setTimeout(() => setMessage({ type: '', text: '' }), 3500);
  };

  const fetchData = async () => {
    try {
      const [profRes, projRes, certRes, connRes] = await Promise.all([
        api.get('/profile'),
        api.get('/projects'),
        api.get('/profile/certifications'),
        api.get('/peers/connections')
      ]);
      setProfile(profRes.data);
      setEditForm(profRes.data);
      setProjects(projRes.data);
      setCerts(certRes.data);
      setConnections(connRes.data || []);
    } catch {
      flash('error', 'Error loading student profile.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
  }, []);

  const handleUpdateProfile = async (e) => {
    e.preventDefault();
    try {
      const payload = {
        ...editForm,
        graduation_year: Number.isNaN(parseInt(editForm.graduation_year, 10)) ? 2026 : parseInt(editForm.graduation_year, 10)
      };
      const res = await api.put('/profile', payload);
      setProfile(res.data);
      setEditForm(res.data);
      setIsEditingProfile(false);
      flash('success', 'Profile updated successfully!');
    } catch {
      flash('error', 'Failed to update profile.');
    }
  };

  const handleAddProject = async (e) => {
    e.preventDefault();
    try {
      await api.post('/projects', newProject);
      setShowProjectModal(false);
      setNewProject({ title: '', description: '', primary_language: '', technologies: '', github_url: '', live_url: '', status: 'Completed' });
      fetchData();
      flash('success', 'Project added to your public profile!');
    } catch {
      flash('error', 'Failed to add project.');
    }
  };

  const handleDeleteProject = async (id) => {
    await api.delete(`/projects/${id}`);
    fetchData();
  };

  const handleAddCert = async (e) => {
    e.preventDefault();
    try {
      await api.post('/profile/certifications', newCert);
      setShowCertModal(false);
      setNewCert({ title: '', issuing_organization: '', completion_date: '', credential_url: '' });
      fetchData();
      flash('success', 'Certification added!');
    } catch {
      flash('error', 'Failed to add certification.');
    }
  };

  const handleDeleteCert = async (id) => {
    await api.delete(`/profile/certifications/${id}`);
    fetchData();
  };

  const handleRespond = async (connId, decision) => {
    await api.put(`/peers/connections/${connId}`, { status: decision });
    flash('success', `Connection ${decision.toLowerCase()}!`);
    fetchData();
  };

  if (loading) {
    return <div className="py-20 text-center text-xs font-mono studio-muted">Loading profile...</div>;
  }

  return (
    <div className="space-y-6 animate-fade-up">
      {message.text && (
        <div className={`p-3.5 rounded-xl border-[1.5px] text-xs font-semibold flex items-center gap-2 ${
          message.type === 'success' ? 'bg-mint-100 text-mint-600 border-mint-500' : 'bg-coral-100 text-coral-600 border-coral-500'
        }`}>
          {message.type === 'success' ? <CheckCircle2 className="w-4 h-4" /> : <AlertCircle className="w-4 h-4" />}
          <span>{message.text}</span>
        </div>
      )}

      {/* Academic Profile */}
      <div className="studio-card p-6 space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-2xl border-[1.5px] border-ink flex items-center justify-center" style={{ background: 'var(--accent)', color: 'var(--accent-fg)' }}>
              <User className="w-5 h-5" />
            </div>
            <div>
              <h2 className="font-display font-bold text-lg">Academic Identity &amp; Public Profile</h2>
              <p className="text-xs studio-muted">Visible to peers from your same college &amp; department</p>
            </div>
          </div>
          <div className="flex items-center gap-2">
            {user?.id && (
              <Link to={`/peers/${user.id}`} className="studio-btn bg-limepulse-400 text-ink px-3.5 py-1.5 text-xs">
                <ExternalLink className="w-3.5 h-3.5" /> View Public Profile
              </Link>
            )}
            <button onClick={() => setIsEditingProfile(!isEditingProfile)} className="studio-btn bg-[var(--bg-subtle)] px-3.5 py-1.5 text-xs">
              {isEditingProfile ? <><X className="w-3.5 h-3.5" /> Cancel</> : <><Edit2 className="w-3.5 h-3.5" /> Edit</>}
            </button>
          </div>
        </div>

        {isEditingProfile ? (
          <form onSubmit={handleUpdateProfile} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-bold mb-1">Full Name</label>
                <input type="text" value={editForm.name || ''} onChange={(e) => setEditForm({ ...editForm, name: e.target.value })} className="studio-input" />
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">Target Role</label>
                <select value={editForm.career_interest || 'Software Engineer'} onChange={(e) => setEditForm({ ...editForm, career_interest: e.target.value })} className="studio-input">
                  {TARGET_ROLES.map(r => <option key={r} value={r}>{r}</option>)}
                </select>
              </div>
            </div>
            <div>
              <label className="block text-xs font-bold mb-1">College / Institution</label>
              <CollegeAutocomplete value={editForm.college} collegeId={editForm.college_id} onSelect={(sel) => setEditForm(prev => ({ ...prev, ...sel }))} />
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <select value={editForm.department || 'CSE'} onChange={(e) => setEditForm({ ...editForm, department: e.target.value })} className="studio-input">
                {DEPARTMENTS.map(d => <option key={d} value={d}>{d}</option>)}
              </select>
              <input type="text" placeholder="Degree" value={editForm.degree || ''} onChange={(e) => setEditForm({ ...editForm, degree: e.target.value })} className="studio-input" />
              <input type="text" placeholder="Semester" value={editForm.semester || ''} onChange={(e) => setEditForm({ ...editForm, semester: e.target.value })} className="studio-input" />
              <input type="number" placeholder="Grad Year" value={editForm.graduation_year ?? 2026} onChange={(e) => setEditForm({ ...editForm, graduation_year: e.target.value })} className="studio-input" />
              <input type="text" placeholder="Phone (private)" value={editForm.phone || ''} onChange={(e) => setEditForm({ ...editForm, phone: e.target.value })} className="studio-input sm:col-span-2" />
            </div>
            <textarea rows={2} placeholder="Short bio..." value={editForm.bio || ''} onChange={(e) => setEditForm({ ...editForm, bio: e.target.value })} className="studio-input" />
            <button type="submit" className="studio-btn studio-btn-accent px-5 py-2.5 text-xs">
              <Save className="w-4 h-4" /> Save Changes
            </button>
          </form>
        ) : (
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
            {[
              { label: 'Name', value: profile?.name },
              { label: 'College', value: profile?.college || 'Not set' },
              { label: 'College ID', value: profile?.college_id || '—', mono: true },
              { label: 'Department / Branch', value: `${profile?.department || '—'} • ${profile?.degree || ''}` },
              { label: 'Semester / Class', value: `${profile?.semester || '—'} (${profile?.graduation_year})` },
              { label: 'Target Role', value: profile?.career_interest || '—' },
            ].map((item) => (
              <div key={item.label} className="p-3.5 rounded-xl studio-subtle">
                <span className="text-[10px] font-mono uppercase studio-muted block">{item.label}</span>
                <p className={`text-xs font-bold mt-0.5 ${item.mono ? 'font-mono studio-accent-text' : ''}`}>{item.value}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Peer Connections Inbox */}
      <div className="studio-card p-6 space-y-3">
        <h3 className="font-display font-bold text-base flex items-center gap-2">
          <Users className="w-4 h-4 studio-accent-text" /> Peer Skill-Swap Connections ({connections.length})
        </h3>
        {connections.length === 0 ? (
          <p className="text-xs studio-muted">
            No connections yet. Add skills you want to learn in the <Link to="/dashboard#my-skills" className="studio-accent-text font-bold underline">Dashboard My Skills</Link> module to match with classmates!
          </p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {connections.map((c) => (
              <div key={c.id} className="p-3.5 studio-card-soft flex items-center justify-between gap-3 text-xs">
                <div>
                  <Link to={`/peers/${c.peer_id}`} className="font-bold studio-accent-text hover:underline">{c.peer_name}</Link>
                  <p className="text-[10px] font-mono studio-muted">
                    {c.department} • Topic: {c.skill_context || 'Skill swap'} • {c.direction}
                  </p>
                </div>
                {c.status === 'Pending' && c.direction === 'received' ? (
                  <div className="flex gap-1.5">
                    <button onClick={() => handleRespond(c.id, 'Accepted')} className="studio-badge bg-mint-500 text-ink cursor-pointer">Accept</button>
                    <button onClick={() => handleRespond(c.id, 'Declined')} className="studio-badge bg-coral-500 text-white cursor-pointer">Decline</button>
                  </div>
                ) : (
                  <span className={`studio-badge ${c.status === 'Accepted' ? 'bg-mint-500 text-ink' : 'bg-[var(--bg-subtle)]'}`}>{c.status}</span>
                )}
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Projects & Certifications */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="studio-card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-display font-bold text-base flex items-center gap-2"><FolderGit2 className="w-4 h-4 text-iris-500" /> Projects Built ({projects.length})</h3>
            <button onClick={() => setShowProjectModal(true)} className="studio-btn bg-iris-500 text-white px-3 py-1.5 text-xs"><Plus className="w-3.5 h-3.5" /> Add</button>
          </div>
          {projects.length === 0 ? (
            <p className="text-xs studio-muted text-center py-6 border-2 border-dashed border-[var(--border-ink)]/20 rounded-xl">No projects yet.</p>
          ) : (
            <div className="space-y-3">
              {projects.map((p) => (
                <div key={p.id} className="p-3.5 studio-card-soft space-y-1.5">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <h4 className="font-bold text-xs">{p.title}</h4>
                      {p.primary_language && <span className="studio-badge bg-limepulse-400 text-ink text-[9px]">{p.primary_language}</span>}
                    </div>
                    <button onClick={() => handleDeleteProject(p.id)} className="studio-muted hover:text-coral-500"><Trash2 className="w-3.5 h-3.5" /></button>
                  </div>
                  <p className="text-[11px] studio-muted">{p.description}</p>
                  <p className="text-[10px] font-mono studio-accent-text">{p.technologies}</p>
                  <div className="flex gap-3 text-[11px] font-bold">
                    {p.github_url && <a href={p.github_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:underline">Source / Repo <ExternalLink className="w-3 h-3" /></a>}
                    {p.live_url && <a href={p.live_url} target="_blank" rel="noreferrer" className="studio-accent-text inline-flex items-center gap-1 hover:underline">Live <ExternalLink className="w-3 h-3" /></a>}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="studio-card p-6 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="font-display font-bold text-base flex items-center gap-2"><Award className="w-4 h-4 text-coral-500" /> Certifications ({certs.length})</h3>
            <button onClick={() => setShowCertModal(true)} className="studio-btn bg-coral-500 text-white px-3 py-1.5 text-xs"><Plus className="w-3.5 h-3.5" /> Add</button>
          </div>
          {certs.length === 0 ? (
            <p className="text-xs studio-muted text-center py-6 border-2 border-dashed border-[var(--border-ink)]/20 rounded-xl">No certifications yet.</p>
          ) : (
            <div className="space-y-3">
              {certs.map((c) => (
                <div key={c.id} className="p-3.5 studio-card-soft flex items-start justify-between gap-2">
                  <div>
                    <h4 className="font-bold text-xs">{c.title}</h4>
                    <p className="text-[11px] studio-muted">{c.issuing_organization} {c.completion_date ? `• ${c.completion_date}` : ''}</p>
                  </div>
                  <button onClick={() => handleDeleteCert(c.id)} className="studio-muted hover:text-coral-500"><Trash2 className="w-3.5 h-3.5" /></button>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Add Project Modal */}
      {showProjectModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4" onClick={() => setShowProjectModal(false)}>
          <div className="studio-card max-w-lg w-full p-6 space-y-4" onClick={(e) => e.stopPropagation()}>
            <h3 className="font-display font-bold text-lg">Add Project</h3>
            <form onSubmit={handleAddProject} className="space-y-3">
              <input type="text" required placeholder="Project Title" value={newProject.title} onChange={(e) => setNewProject({ ...newProject, title: e.target.value })} className="studio-input" />
              <div className="grid grid-cols-2 gap-3">
                <input type="text" required placeholder="Primary Language (e.g. Java, Python)" value={newProject.primary_language} onChange={(e) => setNewProject({ ...newProject, primary_language: e.target.value })} className="studio-input" />
                <input type="text" required placeholder="Tech Stack (comma separated)" value={newProject.technologies} onChange={(e) => setNewProject({ ...newProject, technologies: e.target.value })} className="studio-input" />
              </div>
              <textarea rows={2} required placeholder="Key details & description" value={newProject.description} onChange={(e) => setNewProject({ ...newProject, description: e.target.value })} className="studio-input" />
              <div className="grid grid-cols-2 gap-3">
                <input type="url" placeholder="Full Source Code / GitHub URL" value={newProject.github_url} onChange={(e) => setNewProject({ ...newProject, github_url: e.target.value })} className="studio-input" />
                <input type="url" placeholder="Live Demo URL (optional)" value={newProject.live_url} onChange={(e) => setNewProject({ ...newProject, live_url: e.target.value })} className="studio-input" />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setShowProjectModal(false)} className="studio-btn bg-[var(--bg-subtle)] px-4 py-2 text-xs">Cancel</button>
                <button type="submit" className="studio-btn bg-iris-500 text-white px-4 py-2 text-xs">Save Project</button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Add Certification Modal */}
      {showCertModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4" onClick={() => setShowCertModal(false)}>
          <div className="studio-card max-w-md w-full p-6 space-y-4" onClick={(e) => e.stopPropagation()}>
            <h3 className="font-display font-bold text-lg">Add Certification</h3>
            <form onSubmit={handleAddCert} className="space-y-3">
              <input type="text" required placeholder="Certificate Name" value={newCert.title} onChange={(e) => setNewCert({ ...newCert, title: e.target.value })} className="studio-input" />
              <input type="text" required placeholder="Issuing Organization" value={newCert.issuing_organization} onChange={(e) => setNewCert({ ...newCert, issuing_organization: e.target.value })} className="studio-input" />
              <input type="text" placeholder="Date (e.g. 2026-08)" value={newCert.completion_date} onChange={(e) => setNewCert({ ...newCert, completion_date: e.target.value })} className="studio-input" />
              <input type="url" placeholder="Credential URL" value={newCert.credential_url} onChange={(e) => setNewCert({ ...newCert, credential_url: e.target.value })} className="studio-input" />
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setShowCertModal(false)} className="studio-btn bg-[var(--bg-subtle)] px-4 py-2 text-xs">Cancel</button>
                <button type="submit" className="studio-btn bg-coral-500 text-white px-4 py-2 text-xs">Save</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};

export default ProfilePage;
