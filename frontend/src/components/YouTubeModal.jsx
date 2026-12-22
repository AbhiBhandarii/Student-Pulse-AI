import React, { useState, useEffect } from 'react';
import { X, Play, ExternalLink, Loader2, Youtube, Globe, Sparkles } from 'lucide-react';
import api from '../services/api';

const YouTubeModal = ({ skillName, onClose }) => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!skillName) return;
    const load = async () => {
      setLoading(true);
      try {
        const res = await api.get(`/resources/youtube?skill=${encodeURIComponent(skillName)}`);
        setData(res.data);
      } catch (err) {
        setData({
          skill: skillName,
          playlists: [],
          youtube_search_url: `https://www.youtube.com/results?search_query=${encodeURIComponent(skillName + ' full course playlist')}`
        });
      } finally {
        setLoading(false);
      }
    };
    load();
  }, [skillName]);

  if (!skillName) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-sm p-4" onClick={onClose}>
      <div
        className="studio-card max-w-xl w-full p-6 space-y-5 max-h-[85vh] overflow-y-auto animate-fade-up"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-4">
          <div>
            <span className="studio-badge bg-coral-500 text-white mb-2">
              <Youtube className="w-3.5 h-3.5" />
              <span>FAMOUS INSTRUCTOR PLAYLISTS</span>
            </span>
            <h3 className="text-xl font-bold tracking-tight">Learn {skillName} on YouTube</h3>
            <p className="text-xs studio-muted mt-0.5">
              Curated playlists from trusted educators (Gate Smashers, Striver, Abdul Bari, Kunal Kushwaha, Corey Schafer &amp; more).
            </p>
          </div>
          <button
            onClick={onClose}
            className="p-1.5 rounded-lg studio-subtle hover:bg-coral-500 hover:text-white transition-colors"
            aria-label="Close modal"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {loading ? (
          <div className="py-10 text-center text-xs studio-muted flex flex-col items-center gap-2">
            <Loader2 className="w-6 h-6 animate-spin text-coral-500" />
            <span>Finding top playlists for {skillName}...</span>
          </div>
        ) : (
          <div className="space-y-3">
            {data?.playlists?.length > 0 ? (
              data.playlists.map((pl) => (
                <a
                  key={pl.id || pl.url}
                  href={pl.url}
                  target="_blank"
                  rel="noreferrer"
                  className="block p-4 studio-card-soft studio-card-hover group"
                >
                  <div className="flex items-start justify-between gap-3">
                    <div className="space-y-1">
                      <div className="flex flex-wrap items-center gap-1.5">
                        <span className="studio-badge bg-limepulse-400 text-ink">
                          {pl.instructor}
                        </span>
                        <span className="studio-badge bg-paper-soft text-ink dark:bg-ink-panel dark:text-slate-200">
                          <Globe className="w-3 h-3" />
                          {pl.language}
                        </span>
                        <span className="text-[10px] font-mono studio-muted">{pl.difficulty}</span>
                      </div>
                      <h4 className="font-bold text-sm group-hover:text-cobalt-500 transition-colors">
                        {pl.title}
                      </h4>
                      <p className="text-xs studio-muted leading-relaxed">{pl.description}</p>
                    </div>
                    <div className="w-10 h-10 rounded-xl bg-coral-500 text-white border-[1.5px] border-ink flex items-center justify-center shrink-0 group-hover:scale-105 transition-transform">
                      <Play className="w-4 h-4 fill-current ml-0.5" />
                    </div>
                  </div>
                </a>
              ))
            ) : (
              <div className="p-4 studio-subtle rounded-xl text-xs space-y-1">
                <p className="font-bold flex items-center gap-1.5">
                  <Sparkles className="w-4 h-4 text-cobalt-500" />
                  No curated playlist saved for &ldquo;{skillName}&rdquo; yet.
                </p>
                <p className="studio-muted">
                  Use the direct YouTube playlist search button below to discover top instructor courses immediately.
                </p>
              </div>
            )}

            {data?.youtube_search_url && (
              <a
                href={data.youtube_search_url}
                target="_blank"
                rel="noreferrer"
                className="studio-btn w-full py-2.5 px-4 bg-coral-500 text-white text-xs"
              >
                <Youtube className="w-4 h-4" />
                <span>Search More &ldquo;{skillName}&rdquo; Playlists on YouTube</span>
                <ExternalLink className="w-3.5 h-3.5" />
              </a>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default YouTubeModal;
