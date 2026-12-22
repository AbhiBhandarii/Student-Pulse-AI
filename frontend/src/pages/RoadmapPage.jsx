import React, { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import {
  Milestone,
  CheckCircle2,
  Clock,
  BookOpen,
  Youtube,
  ExternalLink,
  Circle,
  Search
} from 'lucide-react';
import api from '../services/api';

const STATUS_STYLE = {
  'Not Started': 'bg-[var(--bg-subtle)]',
  'In Progress': 'bg-limepulse-400 text-ink',
  'Done': 'bg-mint-500 text-ink',
};

const RoadmapPage = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const initialSkill = searchParams.get('skill') || 'Operating Systems';
  const [skillsList, setSkillsList] = useState([]);
  const [selectedSkill, setSelectedSkill] = useState(initialSkill);
  const [customSkill, setCustomSkill] = useState('');
  const [tree, setTree] = useState(null);
  const [activeNode, setActiveNode] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.get('/roadmap/skills').then(res => setSkillsList(res.data.skills || [])).catch(() => {});
  }, []);

  const loadTree = async (skill) => {
    setLoading(true);
    try {
      const res = await api.get(`/roadmap/tree?skill=${encodeURIComponent(skill)}`);
      setTree(res.data);
      setActiveNode(res.data.nodes?.[0] || null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadTree(selectedSkill);
  }, [selectedSkill]);

  const handleSelectSkill = (sk) => {
    setSelectedSkill(sk);
    setSearchParams({ skill: sk });
  };

  const handleCustomSubmit = (e) => {
    e.preventDefault();
    if (!customSkill.trim()) return;
    handleSelectSkill(customSkill.trim());
    setCustomSkill('');
  };

  const handleNodeStatus = async (nodeId, nextStatus) => {
    const res = await api.put('/roadmap/tree/node', {
      skill_key: tree.skill_key,
      node_id: nodeId,
      status: nextStatus
    });
    setTree(res.data);
    const updated = res.data.nodes.find(n => n.id === nodeId);
    if (updated) setActiveNode(updated);
  };

  return (
    <div className="space-y-6 animate-fade-up">
      {/* Header + Skill Picker */}
      <div className="studio-card p-6 space-y-4">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4">
          <div className="space-y-1">
            <span className="studio-badge bg-limepulse-400 text-ink">
              <Milestone className="w-3 h-3" /> ROADMAP.SH STYLE NODE TREE
            </span>
            <h2 className="text-2xl font-display font-bold">{tree?.title || 'Visual Skill Roadmaps'}</h2>
            <p className="text-xs studio-muted">{tree?.subtitle || 'Pick a target skill to unlock an interactive step-by-step roadmap with embedded Docs & YouTube playlists.'}</p>
          </div>
          {tree && (
            <div className="studio-subtle p-3.5 rounded-2xl text-center shrink-0 min-w-[140px]">
              <span className="font-display font-bold text-2xl">{tree.progress_percentage}%</span>
              <p className="text-[10px] font-mono studio-muted">{tree.completed_nodes}/{tree.total_nodes} nodes done</p>
            </div>
          )}
        </div>

        <div className="flex flex-wrap items-center gap-2">
          {skillsList.map((sk) => (
            <button
              key={sk}
              onClick={() => handleSelectSkill(sk)}
              className={`studio-btn px-3 py-1.5 text-xs ${selectedSkill.toLowerCase() === sk.toLowerCase() ? 'studio-btn-accent' : 'bg-[var(--bg-subtle)]'}`}
            >
              {sk}
            </button>
          ))}
          <form onSubmit={handleCustomSubmit} className="flex items-center gap-1.5 ml-auto">
            <div className="relative">
              <Search className="w-3.5 h-3.5 studio-muted absolute left-2.5 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="text"
                value={customSkill}
                onChange={(e) => setCustomSkill(e.target.value)}
                placeholder="Any custom skill..."
                className="studio-input py-1.5 pl-8 text-xs !w-44"
              />
            </div>
            <button type="submit" className="studio-btn bg-limepulse-400 text-ink px-3 py-1.5 text-xs">Generate</button>
          </form>
        </div>
      </div>

      {loading ? (
        <div className="py-16 text-center text-xs font-mono studio-muted">Building visual roadmap graph...</div>
      ) : tree && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
          {/* LEFT: Visual Vertical Spine + Branching Nodes (roadmap.sh layout) */}
          <div className="lg:col-span-7 relative">
            {/* Vertical Connecting Spine */}
            <div className="absolute left-6 sm:left-1/2 top-4 bottom-4 w-1 -translate-x-1/2 bg-[var(--border-ink)]/30 rounded-full pointer-events-none" />

            <div className="space-y-6 relative z-10">
              {tree.nodes.map((node, idx) => {
                const isSelected = activeNode?.id === node.id;
                const alignRight = idx % 2 === 1;
                return (
                  <div key={node.id} className={`flex flex-col sm:flex-row items-start sm:items-center gap-3 ${alignRight ? 'sm:flex-row-reverse' : ''}`}>
                    {/* Node Card */}
                    <div className="w-full sm:w-[46%] pl-14 sm:pl-0">
                      <button
                        type="button"
                        onClick={() => setActiveNode(node)}
                        className={`w-full text-left p-4 studio-card transition-all ${
                          isSelected ? 'ring-4 ring-limepulse-400 -translate-y-0.5' : 'studio-card-hover'
                        }`}
                      >
                        <div className="flex items-center justify-between gap-2 mb-1">
                          <span className="font-mono text-[10px] font-bold uppercase studio-muted">
                            Step {node.step} • {node.level}
                          </span>
                          <span className={`studio-badge text-[9px] ${STATUS_STYLE[node.status] || STATUS_STYLE['Not Started']}`}>
                            {node.status}
                          </span>
                        </div>
                        <h3 className="font-display font-bold text-sm">{node.title}</h3>
                        {/* Branch chips */}
                        <div className="flex flex-wrap gap-1 mt-2">
                          {node.branches?.map((br) => (
                            <span key={br} className="px-2 py-0.5 rounded-md bg-[var(--bg-subtle)] text-[10px] font-mono">
                              {br}
                            </span>
                          ))}
                        </div>
                      </button>
                    </div>

                    {/* Center Spine Marker */}
                    <div className={`w-9 h-9 rounded-full border-[2px] border-ink flex items-center justify-center shrink-0 absolute left-1.5 sm:static font-mono font-bold text-xs ${
                      node.status === 'Done'
                        ? 'bg-mint-500 text-ink'
                        : node.status === 'In Progress'
                          ? 'bg-limepulse-400 text-ink'
                          : 'bg-[var(--bg-surface)]'
                    }`}>
                      {node.status === 'Done' ? <CheckCircle2 className="w-4 h-4" /> : node.status === 'In Progress' ? <Clock className="w-4 h-4" /> : <Circle className="w-3.5 h-3.5" />}
                    </div>

                    <div className="hidden sm:block sm:w-[46%]" />
                  </div>
                );
              })}
            </div>
          </div>

          {/* RIGHT: Sticky Selected Node Details + Embedded Docs & YouTube Playlists */}
          <div className="lg:col-span-5 lg:sticky lg:top-20">
            {activeNode && (
              <div className="studio-card p-6 space-y-4">
                <div className="space-y-1">
                  <span className="studio-badge bg-[var(--bg-subtle)]">STEP {activeNode.step} • {activeNode.level}</span>
                  <h3 className="font-display font-bold text-xl pt-1">{activeNode.title}</h3>
                  <p className="text-xs studio-muted leading-relaxed">{activeNode.summary}</p>
                </div>

                {/* Status Switcher */}
                <div className="space-y-1.5">
                  <span className="text-[10px] font-mono uppercase studio-muted font-bold block">Update Progress</span>
                  <div className="grid grid-cols-3 gap-2">
                    {['Not Started', 'In Progress', 'Done'].map((st) => (
                      <button
                        key={st}
                        onClick={() => handleNodeStatus(activeNode.id, st)}
                        className={`studio-btn py-1.5 px-2 text-[11px] ${activeNode.status === st ? STATUS_STYLE[st] : 'bg-[var(--bg-subtle)]'}`}
                      >
                        {st}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Key Subtopics */}
                <div className="space-y-1.5">
                  <span className="text-[10px] font-mono uppercase studio-muted font-bold block">Subtopics Covered</span>
                  <div className="flex flex-wrap gap-1.5">
                    {activeNode.branches?.map((b) => (
                      <span key={b} className="studio-badge bg-[var(--bg-subtle)]">{b}</span>
                    ))}
                  </div>
                </div>

                {/* Embedded Docs */}
                {activeNode.docs?.url && (
                  <div className="space-y-1.5 pt-2 border-t border-dashed border-[var(--border-ink)]/20">
                    <span className="text-[10px] font-mono uppercase studio-muted font-bold block">Official Documentation</span>
                    <a href={activeNode.docs.url} target="_blank" rel="noreferrer" className="studio-card-soft p-3 flex items-center justify-between gap-2 text-xs font-bold hover:bg-limepulse-400 hover:text-ink transition-colors">
                      <span className="inline-flex items-center gap-2"><BookOpen className="w-4 h-4" /> {activeNode.docs.title}</span>
                      <ExternalLink className="w-3.5 h-3.5" />
                    </a>
                  </div>
                )}

                {/* Embedded YouTube Playlists */}
                <div className="space-y-2 pt-2 border-t border-dashed border-[var(--border-ink)]/20">
                  <span className="text-[10px] font-mono uppercase studio-muted font-bold block">Curated YouTube Playlists</span>
                  {activeNode.playlists?.length > 0 ? activeNode.playlists.map((pl) => (
                    <a key={pl.url} href={pl.url} target="_blank" rel="noreferrer" className="studio-card-soft p-3 flex items-start justify-between gap-2 hover:bg-coral-100 dark:hover:bg-coral-500/20 transition-colors">
                      <div className="space-y-0.5">
                        <span className="studio-badge bg-coral-500 text-white text-[9px]">{pl.instructor}</span>
                        <p className="text-xs font-bold">{pl.title}</p>
                        <p className="text-[10px] font-mono studio-muted">{pl.language}</p>
                      </div>
                      <Youtube className="w-5 h-5 text-coral-500 shrink-0 mt-1" />
                    </a>
                  )) : null}
                  {activeNode.youtube_search_url && (
                    <a href={activeNode.youtube_search_url} target="_blank" rel="noreferrer" className="studio-btn bg-coral-500 text-white w-full py-2 text-xs">
                      <Youtube className="w-3.5 h-3.5" /> Search More Playlists <ExternalLink className="w-3 h-3" />
                    </a>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  );
};

export default RoadmapPage;
