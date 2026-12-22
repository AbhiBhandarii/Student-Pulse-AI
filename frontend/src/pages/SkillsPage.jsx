import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  CheckCircle2,
  Plus,
  Trash2,
  AlertCircle,
  Award,
  Youtube,
  Share2,
  EyeOff,
  X
} from 'lucide-react';
import api from '../services/api';
import YouTubeModal from '../components/YouTubeModal';

const SkillsPage = () => {
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [showAddModal, setShowAddModal] = useState(false);
  const [youtubeSkill, setYoutubeSkill] = useState('');
  const [newSkill, setNewSkill] = useState({
    skill_name: '',
    category: 'Computer Science',
    self_reported_level: 'Intermediate',
    is_shareable: true,
    learning_note: ''
  });

  const fetchSkills = async () => {
    setError('');
    try {
      const res = await api.get('/skills/my-skills');
      setSkills(res.data);
    } catch {
      setError('Failed to load your skills.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchSkills();
  }, []);

  const handleAddSkill = async (e) => {
    e.preventDefault();
    if (!newSkill.skill_name.trim()) return;
    try {
      await api.post('/skills/my-skills', newSkill);
      setShowAddModal(false);
      setNewSkill({ skill_name: '', category: 'Computer Science', self_reported_level: 'Intermediate', is_shareable: true, learning_note: '' });
      fetchSkills();
    } catch (err) {
      setError(err.response?.data?.detail || 'Error adding skill.');
    }
  };

  const handleUpdateSkill = async (id, patch) => {
    try {
      const res = await api.put(`/skills/my-skills/${id}`, patch);
      setSkills(prev => prev.map(s => (s.id === id ? res.data : s)));
    } catch {
      setError('Error updating skill.');
    }
  };

  const handleDeleteSkill = async (id) => {
    try {
      await api.delete(`/skills/my-skills/${id}`);
      setSkills(prev => prev.filter(s => s.id !== id));
    } catch {
      setError('Error deleting skill.');
    }
  };

  const categories = ['All', ...Array.from(new Set(skills.map(s => s.category)))];
  const filteredSkills = selectedCategory === 'All' ? skills : skills.filter(s => s.category === selectedCategory);

  if (loading) {
    return <div className="py-20 text-center text-xs font-mono studio-muted">Loading skills...</div>;
  }

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="studio-card p-6 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="space-y-1.5">
          <div className="flex flex-wrap gap-2">
            <span className="studio-badge bg-mint-500 text-ink">
              <Award className="w-3 h-3" />
              DUAL INDICATOR
            </span>
            <span className="studio-badge bg-limepulse-400 text-ink">
              <Share2 className="w-3 h-3" />
              CAMPUS SHARING
            </span>
          </div>
          <h2 className="text-2xl font-display font-bold">Skills, Notes & YouTube Learning</h2>
          <p className="text-xs studio-muted max-w-2xl">
            Add skills you know, share notes with classmates in your same college, and tap <strong>Watch Playlist</strong> on any skill for famous instructor YouTube courses.
          </p>
        </div>
        <button onClick={() => setShowAddModal(true)} className="studio-btn bg-cobalt-500 text-white px-4 py-2.5 text-xs shrink-0">
          <Plus className="w-4 h-4" />
          <span>Add Skill</span>
        </button>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Quick Famous Playlists Chips */}
      <div className="flex flex-wrap items-center gap-2">
        <span className="text-[11px] font-mono font-bold uppercase studio-muted mr-1">Quick learn:</span>
        {['Operating Systems', 'DBMS', 'Computer Networks', 'Data Structures & Algorithms', 'Core Java', 'Python', 'React.js'].map((sk) => (
          <button
            key={sk}
            onClick={() => setYoutubeSkill(sk)}
            className="studio-badge bg-coral-100 text-coral-600 border-coral-500 hover:bg-coral-500 hover:text-white cursor-pointer transition-colors"
          >
            <Youtube className="w-3 h-3" />
            <span>{sk}</span>
          </button>
        ))}
      </div>

      {/* Category Filters */}
      <div className="flex items-center gap-2 overflow-x-auto pb-1">
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setSelectedCategory(cat)}
            className={`studio-btn px-3 py-1.5 text-xs whitespace-nowrap ${
              selectedCategory === cat ? 'bg-cobalt-500 text-white' : 'bg-[var(--bg-surface)]'
            }`}
          >
            {cat}
          </button>
        ))}
      </div>

      {filteredSkills.length === 0 ? (
        <div className="studio-card p-12 text-center space-y-3">
          <AlertCircle className="w-8 h-8 studio-muted mx-auto" />
          <h3 className="font-display font-bold text-base">No skills recorded yet</h3>
          <button onClick={() => setShowAddModal(true)} className="studio-btn bg-limepulse-400 text-ink px-4 py-2 text-xs">
            <Plus className="w-3.5 h-3.5" />
            <span>Add Your First Skill</span>
          </button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {filteredSkills.map((s) => (
            <div key={s.id} className="studio-card studio-card-hover p-5 flex flex-col justify-between gap-4">
              <div className="space-y-3">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <span className="text-[10px] font-mono uppercase studio-muted">{s.category}</span>
                    <h4 className="font-display font-bold text-lg">{s.skill_name}</h4>
                  </div>
                  <button onClick={() => handleDeleteSkill(s.id)} className="studio-muted hover:text-coral-500 p-1" title="Remove">
                    <Trash2 className="w-4 h-4" />
                  </button>
                </div>

                <div>
                  <label className="text-[10px] font-mono uppercase studio-muted block mb-1">Self-Reported Level</label>
                  <select
                    value={s.self_reported_level}
                    onChange={(e) => handleUpdateSkill(s.id, { self_reported_level: e.target.value })}
                    className="studio-input py-1.5 text-xs font-bold"
                  >
                    <option value="Beginner">Beginner</option>
                    <option value="Intermediate">Intermediate</option>
                    <option value="Advanced">Advanced</option>
                  </select>
                </div>

                <div className="p-3 rounded-xl studio-subtle flex items-center justify-between text-xs">
                  {s.assessment_score !== null ? (
                    <span className="font-bold text-mint-600 dark:text-mint-500 flex items-center gap-1.5">
                      <CheckCircle2 className="w-4 h-4" />
                      Verified: {s.assessment_score}%
                    </span>
                  ) : (
                    <span className="studio-muted">Not tested yet</span>
                  )}
                  <Link to="/assessments" className="text-cobalt-500 font-bold hover:underline text-[11px]">
                    {s.assessment_score !== null ? 'Retake' : 'Verify →'}
                  </Link>
                </div>

                {s.learning_note && (
                  <p className="text-[11px] p-2.5 rounded-xl bg-limepulse-400/20 border border-ink/15">
                    <strong>Note:</strong> {s.learning_note}
                  </p>
                )}
              </div>

              <div className="pt-3 border-t-[1.5px] border-[var(--border-ink)]/15 flex items-center justify-between gap-2">
                <button
                  onClick={() => handleUpdateSkill(s.id, { is_shareable: !s.is_shareable })}
                  className={`studio-badge cursor-pointer ${s.is_shareable ? 'bg-limepulse-400 text-ink' : 'bg-[var(--bg-subtle)]'}`}
                  title="Toggle visibility to peers in your same college"
                >
                  {s.is_shareable ? <Share2 className="w-3 h-3" /> : <EyeOff className="w-3 h-3" />}
                  <span>{s.is_shareable ? 'Shared' : 'Private'}</span>
                </button>

                <button
                  onClick={() => setYoutubeSkill(s.skill_name)}
                  className="studio-btn bg-coral-500 text-white px-2.5 py-1 text-[11px]"
                >
                  <Youtube className="w-3.5 h-3.5" />
                  <span>Playlist</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Add Skill Modal */}
      {showAddModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4" onClick={() => setShowAddModal(false)}>
          <div className="studio-card max-w-md w-full p-6 space-y-4 animate-fade-up" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between">
              <h3 className="font-display font-bold text-lg">Add a Skill</h3>
              <button onClick={() => setShowAddModal(false)} className="p-1.5 rounded-lg studio-subtle"><X className="w-4 h-4" /></button>
            </div>
            <form onSubmit={handleAddSkill} className="space-y-3">
              <div>
                <label className="block text-xs font-bold mb-1">Skill Name</label>
                <input type="text" required placeholder="e.g. Operating Systems, SQL, React.js" value={newSkill.skill_name} onChange={(e) => setNewSkill({ ...newSkill, skill_name: e.target.value })} className="studio-input" />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-bold mb-1">Category</label>
                  <select value={newSkill.category} onChange={(e) => setNewSkill({ ...newSkill, category: e.target.value })} className="studio-input">
                    <option value="Programming">Programming</option>
                    <option value="Computer Science">Computer Science</option>
                    <option value="Web Development">Web Development</option>
                    <option value="Backend Development">Backend Development</option>
                    <option value="Database">Database</option>
                    <option value="AI / ML">AI / ML</option>
                    <option value="Tools">Tools</option>
                    <option value="Professional">Professional</option>
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-bold mb-1">Level</label>
                  <select value={newSkill.self_reported_level} onChange={(e) => setNewSkill({ ...newSkill, self_reported_level: e.target.value })} className="studio-input">
                    <option value="Beginner">Beginner</option>
                    <option value="Intermediate">Intermediate</option>
                    <option value="Advanced">Advanced</option>
                  </select>
                </div>
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">Learning Tip / How you can help peers (Optional)</label>
                <input type="text" placeholder="e.g. Happy to explain CPU scheduling & paging" value={newSkill.learning_note} onChange={(e) => setNewSkill({ ...newSkill, learning_note: e.target.value })} className="studio-input" />
              </div>
              <label className="flex items-center gap-2 text-xs font-medium cursor-pointer">
                <input type="checkbox" checked={newSkill.is_shareable} onChange={(e) => setNewSkill({ ...newSkill, is_shareable: e.target.checked })} />
                <span>Share with peers at my same college</span>
              </label>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setShowAddModal(false)} className="studio-btn bg-[var(--bg-subtle)] px-4 py-2 text-xs">Cancel</button>
                <button type="submit" className="studio-btn bg-limepulse-400 text-ink px-4 py-2 text-xs">Save Skill</button>
              </div>
            </form>
          </div>
        </div>
      )}

      <YouTubeModal skillName={youtubeSkill} onClose={() => setYoutubeSkill('')} />
    </div>
  );
};

export default SkillsPage;
