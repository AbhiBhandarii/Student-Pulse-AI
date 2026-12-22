import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import {
  ArrowLeft,
  UserPlus,
  CheckCircle2,
  ExternalLink,
  Code2,
  GraduationCap,
  Award,
  AlertCircle,
  Sparkles,
  BookOpen
} from 'lucide-react';
import api from '../services/api';

const PeerProfilePage = () => {
  const { userId } = useParams();
  const [peer, setPeer] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [statusMsg, setStatusMsg] = useState('');

  const loadPeer = async () => {
    setError('');
    try {
      const res = await api.get(`/peers/${userId}`);
      setPeer(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not load student profile.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadPeer();
  }, [userId]);

  const handleConnect = async () => {
    try {
      const res = await api.post(`/peers/${userId}/connect`, {
        skill_context: peer.skills_have?.[0]?.skill_name || 'Peer Learning'
      });
      setStatusMsg(res.data.message);
      loadPeer();
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not send request.');
    }
  };

  const handleRespond = async (connId, decision) => {
    try {
      await api.put(`/peers/connections/${connId}`, { status: decision });
      setStatusMsg(`Connection ${decision.toLowerCase()}!`);
      loadPeer();
    } catch {
      setError('Could not update connection.');
    }
  };

  if (loading) {
    return <div className="py-20 text-center text-xs font-mono studio-muted">Loading public student profile...</div>;
  }

  if (error || !peer) {
    return (
      <div className="space-y-4">
        <div className="p-4 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold flex items-center gap-2">
          <AlertCircle className="w-4 h-4" />
          <span>{error || 'Student not found.'}</span>
        </div>
        <Link to="/dashboard" className="studio-btn bg-[var(--bg-subtle)] px-4 py-2 text-xs">
          <ArrowLeft className="w-4 h-4" /> Back to Dashboard
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="flex items-center justify-between gap-3">
        <Link to="/dashboard" className="studio-btn bg-[var(--bg-surface)] px-3.5 py-1.5 text-xs">
          <ArrowLeft className="w-3.5 h-3.5" /> Back
        </Link>
        {peer.is_me && (
          <Link to="/profile" className="studio-btn bg-limepulse-400 text-ink px-3.5 py-1.5 text-xs">
            Edit My Profile
          </Link>
        )}
      </div>

      {statusMsg && (
        <div className="p-3 rounded-xl bg-mint-100 text-mint-600 border-[1.5px] border-mint-500 text-xs font-bold flex items-center gap-2">
          <CheckCircle2 className="w-4 h-4" />
          <span>{statusMsg}</span>
        </div>
      )}

      {/* Header Card */}
      <div className="studio-card p-6 sm:p-8 flex flex-col md:flex-row md:items-center justify-between gap-5">
        <div className="flex items-start gap-4">
          <div className="w-16 h-16 rounded-2xl border-[1.5px] border-ink flex items-center justify-center font-display font-bold text-2xl shrink-0" style={{ background: 'var(--accent)', color: 'var(--accent-fg)' }}>
            {peer.name.charAt(0).toUpperCase()}
          </div>
          <div className="space-y-1">
            <div className="flex flex-wrap items-center gap-2">
              <h2 className="text-2xl font-display font-bold">{peer.name}</h2>
              {peer.is_me && <span className="studio-badge bg-limepulse-400 text-ink">YOU</span>}
            </div>
            <p className="text-xs font-mono studio-muted flex flex-wrap items-center gap-2">
              <span className="inline-flex items-center gap-1"><GraduationCap className="w-3.5 h-3.5" /> {peer.college || 'College not set'}</span>
              {peer.department && <span>• {peer.department}</span>}
              {peer.semester && <span>• {peer.semester}</span>}
            </p>
            {peer.career_interest && (
              <span className="studio-badge bg-[var(--bg-subtle)] mt-1">Target: {peer.career_interest}</span>
            )}
            {peer.bio && <p className="text-xs studio-muted pt-1 max-w-2xl">{peer.bio}</p>}
          </div>
        </div>

        {!peer.is_me && (
          <div className="shrink-0 flex gap-2">
            {!peer.connection ? (
              <button onClick={handleConnect} className="studio-btn bg-limepulse-400 text-ink px-5 py-2.5 text-xs">
                <UserPlus className="w-4 h-4" /> Connect for Skill Swap
              </button>
            ) : peer.connection.status === 'Pending' && peer.connection.direction === 'received' ? (
              <>
                <button onClick={() => handleRespond(peer.connection.id, 'Accepted')} className="studio-btn bg-mint-500 text-ink px-4 py-2 text-xs">Accept</button>
                <button onClick={() => handleRespond(peer.connection.id, 'Declined')} className="studio-btn bg-coral-500 text-white px-4 py-2 text-xs">Decline</button>
              </>
            ) : (
              <span className="studio-badge bg-mint-500 text-ink px-3 py-1.5">{peer.connection.status}</span>
            )}
          </div>
        )}
      </div>

      {/* Skills Have & Want Side by Side */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
        <div className="studio-card p-6 space-y-3">
          <h3 className="font-display font-bold text-base flex items-center gap-2">
            <Sparkles className="w-4 h-4 text-mint-500" /> Skills I Have ({peer.skills_have.length})
          </h3>
          {peer.skills_have.length === 0 ? (
            <p className="text-xs studio-muted">No public skills shared yet.</p>
          ) : (
            <div className="space-y-2">
              {peer.skills_have.map((s) => (
                <div key={s.skill_name} className="p-3 rounded-xl studio-subtle space-y-0.5 text-xs">
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-bold">{s.skill_name}</span>
                    <span className="studio-badge bg-[var(--bg-surface)] text-[9px]">{s.level}</span>
                  </div>
                  {s.assessment_score !== null && (
                    <span className="text-[10px] font-mono text-mint-600 font-bold">
                      Verified {s.assessment_score}% {s.mastery_verified ? '• Hard Mastery' : ''}
                    </span>
                  )}
                  {s.learning_note && <p className="text-[11px] studio-muted">{s.learning_note}</p>}
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="studio-card p-6 space-y-3">
          <h3 className="font-display font-bold text-base flex items-center gap-2">
            <BookOpen className="w-4 h-4 text-coral-500" /> Skills I Want to Learn ({peer.skills_want.length})
          </h3>
          {peer.skills_want.length === 0 ? (
            <p className="text-xs studio-muted">No learning goals listed yet.</p>
          ) : (
            <div className="space-y-2">
              {peer.skills_want.map((w) => (
                <div key={w.skill_name} className="p-3 rounded-xl studio-subtle text-xs">
                  <span className="font-bold">{w.skill_name}</span>
                  {w.goal_note && <p className="text-[11px] studio-muted mt-0.5">{w.goal_note}</p>}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Projects Built (Primary Language + Details + Full Source Code Link) */}
      <div className="studio-card p-6 space-y-4">
        <h3 className="font-display font-bold text-base flex items-center gap-2">
          <Code2 className="w-4 h-4 studio-accent-text" /> Projects Built ({peer.projects.length})
        </h3>
        {peer.projects.length === 0 ? (
          <p className="text-xs studio-muted">No projects added yet.</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {peer.projects.map((p) => (
              <div key={p.id} className="p-4 studio-card-soft space-y-2">
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <h4 className="font-display font-bold text-sm">{p.title}</h4>
                  {p.primary_language && (
                    <span className="studio-badge bg-limepulse-400 text-ink">{p.primary_language}</span>
                  )}
                </div>
                <p className="text-xs studio-muted leading-relaxed">{p.description}</p>
                <p className="text-[10px] font-mono studio-accent-text">{p.technologies}</p>
                <div className="flex flex-wrap gap-3 pt-1 text-xs font-bold">
                  {p.github_url && (
                    <a href={p.github_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 hover:underline">
                      Source Code / Repo <ExternalLink className="w-3 h-3" />
                    </a>
                  )}
                  {p.live_url && (
                    <a href={p.live_url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 studio-accent-text hover:underline">
                      Live Demo <ExternalLink className="w-3 h-3" />
                    </a>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Verified Certificates */}
      {peer.certificates?.length > 0 && (
        <div className="studio-card p-6 space-y-3">
          <h3 className="font-display font-bold text-base flex items-center gap-2">
            <Award className="w-4 h-4 text-mint-500" /> Verified Certificates
          </h3>
          <div className="flex flex-wrap gap-2.5">
            {peer.certificates.map((c) => (
              <span key={c.cert_code} className="studio-badge bg-mint-500 text-ink px-3 py-1.5">
                {c.category} • {c.score}/{c.total_questions} ({c.cert_code})
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default PeerProfilePage;
