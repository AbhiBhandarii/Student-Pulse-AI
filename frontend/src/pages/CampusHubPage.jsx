import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Users,
  GraduationCap,
  Search,
  Plus,
  ThumbsUp,
  MessageSquare,
  Send,
  Youtube,
  ExternalLink,
  Trash2,
  Building2,
  CheckCircle2,
  AlertCircle,
  Sparkles,
  X,
  Globe
} from 'lucide-react';
import api from '../services/api';
import YouTubeModal from '../components/YouTubeModal';

const POST_TYPES = ['All', 'Tip', 'Notes', 'Playlist', 'Doubt', 'Study Group'];

const POST_BADGE_COLORS = {
  Tip: 'bg-limepulse-400 text-ink',
  Notes: 'bg-cobalt-500 text-white',
  Playlist: 'bg-coral-500 text-white',
  Doubt: 'bg-iris-500 text-white',
  'Study Group': 'bg-mint-500 text-ink',
};

const CampusHubPage = () => {
  const [overview, setOverview] = useState(null);
  const [posts, setPosts] = useState([]);
  const [activeTab, setActiveTab] = useState('peers');
  const [deptFilter, setDeptFilter] = useState('');
  const [skillFilter, setSkillFilter] = useState('');
  const [searchQ, setSearchQ] = useState('');
  const [postTypeFilter, setPostTypeFilter] = useState('All');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [showPostModal, setShowPostModal] = useState(false);
  const [newPost, setNewPost] = useState({
    title: '',
    content: '',
    skill_tag: '',
    post_type: 'Tip',
    resource_url: ''
  });
  const [commentDrafts, setCommentDrafts] = useState({});
  const [expandedComments, setExpandedComments] = useState({});
  const [youtubeSkill, setYoutubeSkill] = useState('');

  const fetchCampusData = async () => {
    setError('');
    try {
      const peerParams = new URLSearchParams();
      if (deptFilter) peerParams.set('department', deptFilter);
      if (skillFilter) peerParams.set('skill', skillFilter);
      if (searchQ.trim()) peerParams.set('q', searchQ.trim());

      const postParams = new URLSearchParams();
      if (deptFilter) postParams.set('department', deptFilter);
      if (skillFilter) postParams.set('skill', skillFilter);
      if (postTypeFilter !== 'All') postParams.set('post_type', postTypeFilter);

      const [peersRes, postsRes] = await Promise.all([
        api.get(`/campus/peers?${peerParams.toString()}`),
        api.get(`/campus/posts?${postParams.toString()}`)
      ]);
      setOverview(peersRes.data);
      setPosts(postsRes.data || []);
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not load your campus hub.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCampusData();
  }, [deptFilter, skillFilter, postTypeFilter]);

  const handleSearchSubmit = (e) => {
    e.preventDefault();
    fetchCampusData();
  };

  const handleCreatePost = async (e) => {
    e.preventDefault();
    try {
      await api.post('/campus/posts', newPost);
      setShowPostModal(false);
      setNewPost({ title: '', content: '', skill_tag: '', post_type: 'Tip', resource_url: '' });
      setActiveTab('feed');
      fetchCampusData();
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to publish post.');
    }
  };

  const handleUpvote = async (postId) => {
    try {
      const res = await api.post(`/campus/posts/${postId}/upvote`);
      setPosts(prev => prev.map(p => (p.id === postId ? res.data : p)));
    } catch (err) {
      setError('Could not update upvote.');
    }
  };

  const handleAddComment = async (postId) => {
    const body = (commentDrafts[postId] || '').trim();
    if (!body) return;
    try {
      const res = await api.post(`/campus/posts/${postId}/comments`, { body });
      setPosts(prev => prev.map(p => (p.id === postId ? res.data : p)));
      setCommentDrafts(prev => ({ ...prev, [postId]: '' }));
    } catch {
      setError('Could not post reply.');
    }
  };

  const handleDeletePost = async (postId) => {
    try {
      await api.delete(`/campus/posts/${postId}`);
      setPosts(prev => prev.filter(p => p.id !== postId));
    } catch {
      setError('Could not delete post.');
    }
  };

  if (loading) {
    return (
      <div className="py-20 text-center space-y-3">
        <div className="w-10 h-10 border-4 border-cobalt-500 border-t-transparent rounded-full animate-spin mx-auto" />
        <p className="text-xs font-mono studio-muted">Loading your college network...</p>
      </div>
    );
  }

  if (!overview?.college_id) {
    return (
      <div className="studio-card p-10 text-center space-y-4 max-w-xl mx-auto">
        <div className="w-16 h-16 rounded-2xl bg-limepulse-400 border-[1.5px] border-ink flex items-center justify-center mx-auto">
          <GraduationCap className="w-8 h-8 text-ink" />
        </div>
        <h2 className="text-2xl font-display font-bold">Connect your real college first</h2>
        <p className="text-xs studio-muted leading-relaxed">
          Select your university from our live colleges API in your Profile. Once linked, you will only see peers, departments, and shared learnings from <strong>your own campus</strong>.
        </p>
        <Link to="/profile" className="studio-btn bg-cobalt-500 text-white px-6 py-2.5 text-xs">
          <GraduationCap className="w-4 h-4" />
          <span>Select My College</span>
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-up">
      {/* Campus Banner */}
      <div className="studio-card p-6 bg-ink text-white dark:bg-limepulse-400 dark:text-ink flex flex-col lg:flex-row lg:items-center justify-between gap-5">
        <div className="space-y-2">
          <div className="flex flex-wrap items-center gap-2">
            <span className="studio-badge bg-limepulse-400 text-ink dark:bg-ink dark:text-limepulse-400">
              <GraduationCap className="w-3.5 h-3.5" />
              VERIFIED COLLEGE ID: {overview.college_id}
            </span>
            {overview.college_country && (
              <span className="studio-badge bg-white/10 text-white border-white/30 dark:bg-ink/10 dark:text-ink dark:border-ink/30">
                <Globe className="w-3 h-3" />
                {overview.college_country}
              </span>
            )}
          </div>
          <h2 className="text-2xl sm:text-3xl font-display font-bold tracking-tight">
            {overview.college_name}
          </h2>
          <p className="text-xs opacity-80 max-w-2xl">
            {overview.total_students} student{overview.total_students === 1 ? '' : 's'} active across {overview.departments.length} department{overview.departments.length === 1 ? '' : 's'}. Discover what peers know, ask doubts, and share notes or YouTube playlists privately inside your campus.
          </p>
        </div>

        <button
          onClick={() => setShowPostModal(true)}
          className="studio-btn bg-limepulse-400 text-ink dark:bg-ink dark:text-limepulse-400 px-5 py-3 text-xs shrink-0"
        >
          <Plus className="w-4 h-4" />
          <span>Share Learning / Tip</span>
        </button>
      </div>

      {error && (
        <div className="p-3.5 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold flex items-center gap-2">
          <AlertCircle className="w-4 h-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {/* Department & Top Skills Strip */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="studio-card-soft p-4 space-y-2.5">
          <span className="text-[11px] font-mono font-bold uppercase tracking-wider studio-muted flex items-center gap-1.5">
            <Building2 className="w-3.5 h-3.5 text-cobalt-500" />
            Departments on StudentPulse
          </span>
          <div className="flex flex-wrap gap-2">
            <button
              onClick={() => setDeptFilter('')}
              className={`studio-badge cursor-pointer transition-colors ${!deptFilter ? 'bg-cobalt-500 text-white' : 'bg-[var(--bg-subtle)]'}`}
            >
              All ({overview.total_students})
            </button>
            {overview.departments.map((d) => (
              <button
                key={d.department}
                onClick={() => setDeptFilter(deptFilter === d.department ? '' : d.department)}
                className={`studio-badge cursor-pointer transition-colors ${
                  deptFilter === d.department ? 'bg-cobalt-500 text-white' : 'bg-[var(--bg-subtle)] hover:bg-limepulse-400 hover:text-ink'
                }`}
              >
                {d.department} ({d.count})
              </button>
            ))}
          </div>
        </div>

        <div className="studio-card-soft p-4 space-y-2.5">
          <span className="text-[11px] font-mono font-bold uppercase tracking-wider studio-muted flex items-center gap-1.5">
            <Sparkles className="w-3.5 h-3.5 text-iris-500" />
            Skills Students Know Here
          </span>
          <div className="flex flex-wrap gap-2">
            {skillFilter && (
              <button
                onClick={() => setSkillFilter('')}
                className="studio-badge bg-coral-500 text-white cursor-pointer"
              >
                Clear: {skillFilter} ×
              </button>
            )}
            {overview.top_skills.length === 0 ? (
              <span className="text-xs studio-muted">Add shareable skills in Skills page to populate your campus map.</span>
            ) : (
              overview.top_skills.map((s) => (
                <button
                  key={s.skill_name}
                  onClick={() => setSkillFilter(skillFilter === s.skill_name ? '' : s.skill_name)}
                  className={`studio-badge cursor-pointer transition-colors ${
                    skillFilter === s.skill_name ? 'bg-iris-500 text-white' : 'bg-[var(--bg-subtle)] hover:bg-limepulse-400 hover:text-ink'
                  }`}
                >
                  {s.skill_name} • {s.count}
                </button>
              ))
            )}
          </div>
        </div>
      </div>

      {/* Tabs + Search */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="inline-flex gap-2">
          <button
            onClick={() => setActiveTab('peers')}
            className={`studio-btn px-4 py-2 text-xs ${activeTab === 'peers' ? 'bg-cobalt-500 text-white' : 'bg-[var(--bg-surface)]'}`}
          >
            <Users className="w-3.5 h-3.5" />
            <span>Peer Directory ({overview.peers.length})</span>
          </button>
          <button
            onClick={() => setActiveTab('feed')}
            className={`studio-btn px-4 py-2 text-xs ${activeTab === 'feed' ? 'bg-cobalt-500 text-white' : 'bg-[var(--bg-surface)]'}`}
          >
            <MessageSquare className="w-3.5 h-3.5" />
            <span>Shared Learnings ({posts.length})</span>
          </button>
        </div>

        <form onSubmit={handleSearchSubmit} className="relative flex-1 max-w-xs">
          <Search className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
          <input
            type="text"
            value={searchQ}
            onChange={(e) => setSearchQ(e.target.value)}
            placeholder="Search peer, dept, or skill..."
            className="studio-input pl-9 py-2 text-xs"
          />
        </form>
      </div>

      {/* Peers Directory */}
      {activeTab === 'peers' ? (
        overview.peers.length === 0 ? (
          <div className="studio-card p-10 text-center space-y-2 text-xs studio-muted">
            <Users className="w-8 h-8 mx-auto opacity-60" />
            <p className="font-bold text-[var(--ink)]">No peers match this filter yet.</p>
            <p>Try clearing your department/skill filters or invite classmates with your college ID <strong>{overview.college_id}</strong>.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
            {overview.peers.map((peer) => (
              <div key={peer.user_id} className="studio-card studio-card-hover p-5 flex flex-col justify-between gap-4">
                <div className="space-y-3">
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex items-center gap-3">
                      <div className={`w-11 h-11 rounded-2xl border-[1.5px] border-ink flex items-center justify-center font-display font-bold text-sm shrink-0 ${
                        peer.is_me ? 'bg-limepulse-400 text-ink' : 'bg-cobalt-500 text-white'
                      }`}>
                        {peer.name.charAt(0).toUpperCase()}
                      </div>
                      <div>
                        <div className="flex items-center gap-1.5">
                          <h3 className="font-display font-bold text-sm">{peer.name}</h3>
                          {peer.is_me && <span className="studio-badge bg-limepulse-400 text-ink text-[9px] px-1.5 py-0">YOU</span>}
                        </div>
                        <p className="text-[11px] font-mono studio-muted">
                          {peer.department} {peer.semester ? `• ${peer.semester}` : ''}
                        </p>
                      </div>
                    </div>
                  </div>

                  {peer.career_interest && (
                    <span className="studio-badge bg-[var(--bg-subtle)]">
                      Target: {peer.career_interest}
                    </span>
                  )}

                  {peer.bio && (
                    <p className="text-xs studio-muted leading-relaxed line-clamp-2">{peer.bio}</p>
                  )}

                  <div className="space-y-1.5">
                    <span className="text-[10px] font-mono uppercase tracking-wider studio-muted block">
                      Shared Skills ({peer.shared_skills.length})
                    </span>
                    {peer.shared_skills.length === 0 ? (
                      <p className="text-[11px] studio-muted italic">No shared skills added yet.</p>
                    ) : (
                      <div className="flex flex-wrap gap-1.5">
                        {peer.shared_skills.map((sk) => (
                          <button
                            key={sk.skill_name}
                            onClick={() => setYoutubeSkill(sk.skill_name)}
                            title={sk.learning_note || `Click for ${sk.skill_name} YouTube playlists`}
                            className={`studio-badge cursor-pointer transition-transform hover:-translate-y-0.5 ${
                              sk.assessment_score !== null && sk.assessment_score >= 60
                                ? 'bg-mint-500 text-ink'
                                : 'bg-[var(--bg-subtle)]'
                            }`}
                          >
                            {sk.assessment_score !== null && sk.assessment_score >= 60 && (
                              <CheckCircle2 className="w-3 h-3" />
                            )}
                            <span>{sk.skill_name}</span>
                            <span className="opacity-70">• {sk.self_reported_level[0]}</span>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>

                  {peer.shared_skills.some(s => s.learning_note) && (
                    <div className="p-2.5 rounded-xl bg-limepulse-400/20 border border-ink/20 text-[11px]">
                      <span className="font-bold">Peer Note: </span>
                      {peer.shared_skills.find(s => s.learning_note)?.learning_note}
                    </div>
                  )}
                </div>

                <div className="pt-3 border-t-[1.5px] border-[var(--border-ink)]/15 flex items-center justify-between text-[11px] font-mono studio-muted">
                  <span>{peer.projects_count} project{peer.projects_count === 1 ? '' : 's'}</span>
                  <span>{peer.posts_count} shared post{peer.posts_count === 1 ? '' : 's'}</span>
                </div>
              </div>
            ))}
          </div>
        )
      ) : (
        /* Shared Learning Feed */
        <div className="space-y-4">
          <div className="flex flex-wrap gap-2">
            {POST_TYPES.map((t) => (
              <button
                key={t}
                onClick={() => setPostTypeFilter(t)}
                className={`studio-badge cursor-pointer ${
                  postTypeFilter === t ? (POST_BADGE_COLORS[t] || 'bg-ink text-white') : 'bg-[var(--bg-surface)]'
                }`}
              >
                {t}
              </button>
            ))}
          </div>

          {posts.length === 0 ? (
            <div className="studio-card p-10 text-center space-y-3">
              <p className="font-display font-bold text-base">No shared notes yet — be the first on campus!</p>
              <button
                onClick={() => setShowPostModal(true)}
                className="studio-btn bg-limepulse-400 text-ink px-5 py-2 text-xs"
              >
                <Plus className="w-4 h-4" />
                <span>Post a Tip or Playlist</span>
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              {posts.map((post) => {
                const showComments = !!expandedComments[post.id];
                return (
                  <div key={post.id} className="studio-card p-5 space-y-3">
                    <div className="flex items-start justify-between gap-3">
                      <div className="space-y-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className={`studio-badge ${POST_BADGE_COLORS[post.post_type] || 'bg-limepulse-400 text-ink'}`}>
                            {post.post_type}
                          </span>
                          <button
                            onClick={() => setYoutubeSkill(post.skill_tag)}
                            className="studio-badge bg-[var(--bg-subtle)] hover:bg-coral-500 hover:text-white cursor-pointer"
                            title="Watch YouTube playlists for this skill"
                          >
                            <Youtube className="w-3 h-3" />
                            {post.skill_tag}
                          </button>
                          <span className="text-[11px] font-mono studio-muted">
                            {post.author_name} ({post.author_department})
                          </span>
                        </div>
                        <h3 className="font-display font-bold text-base">{post.title}</h3>
                      </div>

                      {post.is_author && (
                        <button
                          onClick={() => handleDeletePost(post.id)}
                          className="p-1.5 rounded-lg studio-subtle hover:bg-coral-500 hover:text-white transition-colors"
                          title="Delete post"
                        >
                          <Trash2 className="w-3.5 h-3.5" />
                        </button>
                      )}
                    </div>

                    <p className="text-xs leading-relaxed opacity-90">{post.content}</p>

                    {post.resource_url && (
                      <a
                        href={post.resource_url}
                        target="_blank"
                        rel="noreferrer"
                        className="inline-flex items-center gap-2 px-3 py-1.5 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-bold hover:opacity-90"
                      >
                        <Youtube className="w-3.5 h-3.5" />
                        <span className="truncate max-w-xs">{post.resource_url}</span>
                        <ExternalLink className="w-3 h-3 shrink-0" />
                      </a>
                    )}

                    <div className="pt-3 border-t-[1.5px] border-[var(--border-ink)]/15 flex items-center justify-between gap-3">
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => handleUpvote(post.id)}
                          className={`studio-btn px-3 py-1 text-xs ${
                            post.has_upvoted ? 'bg-limepulse-400 text-ink' : 'bg-[var(--bg-subtle)]'
                          }`}
                        >
                          <ThumbsUp className="w-3.5 h-3.5" />
                          <span>{post.upvotes}</span>
                        </button>
                        <button
                          onClick={() => setExpandedComments(prev => ({ ...prev, [post.id]: !prev[post.id] }))}
                          className="studio-btn px-3 py-1 text-xs bg-[var(--bg-subtle)]"
                        >
                          <MessageSquare className="w-3.5 h-3.5" />
                          <span>{post.comments.length} Replies</span>
                        </button>
                      </div>
                      <span className="text-[10px] font-mono studio-muted">
                        {new Date(post.created_at).toLocaleDateString()}
                      </span>
                    </div>

                    {showComments && (
                      <div className="pt-3 space-y-2.5 border-t border-dashed border-[var(--border-ink)]/25">
                        {post.comments.map((c) => (
                          <div key={c.id} className="p-2.5 rounded-xl bg-[var(--bg-subtle)] text-xs">
                            <span className="font-bold">{c.author_name}</span>
                            <span className="text-[10px] font-mono studio-muted ml-1.5">({c.author_department})</span>
                            <p className="mt-0.5">{c.body}</p>
                          </div>
                        ))}
                        <div className="flex gap-2">
                          <input
                            type="text"
                            value={commentDrafts[post.id] || ''}
                            onChange={(e) => setCommentDrafts(prev => ({ ...prev, [post.id]: e.target.value }))}
                            placeholder="Write a helpful reply..."
                            className="studio-input py-1.5 text-xs"
                            onKeyDown={(e) => e.key === 'Enter' && handleAddComment(post.id)}
                          />
                          <button
                            onClick={() => handleAddComment(post.id)}
                            className="studio-btn bg-cobalt-500 text-white px-3 py-1.5 text-xs"
                          >
                            <Send className="w-3.5 h-3.5" />
                          </button>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* Share Learning Modal */}
      {showPostModal && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4" onClick={() => setShowPostModal(false)}>
          <div className="studio-card max-w-lg w-full p-6 space-y-4 animate-fade-up" onClick={(e) => e.stopPropagation()}>
            <div className="flex items-center justify-between">
              <h3 className="font-display font-bold text-lg">Share with {overview.college_id} Peers</h3>
              <button onClick={() => setShowPostModal(false)} className="p-1.5 rounded-lg studio-subtle">
                <X className="w-4 h-4" />
              </button>
            </div>
            <form onSubmit={handleCreatePost} className="space-y-3">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="block text-xs font-bold mb-1">Type</label>
                  <select
                    value={newPost.post_type}
                    onChange={(e) => setNewPost({ ...newPost, post_type: e.target.value })}
                    className="studio-input"
                  >
                    {POST_TYPES.filter(t => t !== 'All').map(t => <option key={t} value={t}>{t}</option>)}
                  </select>
                </div>
                <div>
                  <label className="block text-xs font-bold mb-1">Skill / Subject Tag</label>
                  <input
                    type="text"
                    required
                    placeholder="e.g. Operating Systems"
                    value={newPost.skill_tag}
                    onChange={(e) => setNewPost({ ...newPost, skill_tag: e.target.value })}
                    className="studio-input"
                  />
                </div>
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">Title</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. Gate Smashers OS Playlist for Mid-Sems"
                  value={newPost.title}
                  onChange={(e) => setNewPost({ ...newPost, title: e.target.value })}
                  className="studio-input"
                />
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">What did you learn or want to share?</label>
                <textarea
                  rows={3}
                  required
                  placeholder="Share notes, study strategy, or a question for peers across departments..."
                  value={newPost.content}
                  onChange={(e) => setNewPost({ ...newPost, content: e.target.value })}
                  className="studio-input"
                />
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">YouTube / Resource URL (Optional)</label>
                <input
                  type="url"
                  placeholder="https://www.youtube.com/playlist?list=..."
                  value={newPost.resource_url}
                  onChange={(e) => setNewPost({ ...newPost, resource_url: e.target.value })}
                  className="studio-input"
                />
              </div>
              <div className="flex justify-end gap-2 pt-2">
                <button type="button" onClick={() => setShowPostModal(false)} className="studio-btn bg-[var(--bg-subtle)] px-4 py-2 text-xs">
                  Cancel
                </button>
                <button type="submit" className="studio-btn bg-limepulse-400 text-ink px-5 py-2 text-xs">
                  Publish to Campus
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      <YouTubeModal skillName={youtubeSkill} onClose={() => setYoutubeSkill('')} />
    </div>
  );
};

export default CampusHubPage;
