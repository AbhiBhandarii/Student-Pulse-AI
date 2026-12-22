import React, { useState, useEffect, useRef } from 'react';
import { GraduationCap, Search, CheckCircle2, Globe, Loader2, X } from 'lucide-react';
import api from '../services/api';

const CollegeAutocomplete = ({ value, collegeId, onSelect, placeholder = 'Search your real college (e.g. KIET, IIT Delhi, MIT)...' }) => {
  const [query, setQuery] = useState(value || '');
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const [country, setCountry] = useState('');
  const wrapperRef = useRef(null);

  useEffect(() => {
    setQuery(value || '');
  }, [value]);

  useEffect(() => {
    const handleClickOutside = (e) => {
      if (wrapperRef.current && !wrapperRef.current.contains(e.target)) {
        setOpen(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  useEffect(() => {
    const q = query.trim();
    if (q.length < 2 || !open) {
      return;
    }
    const timer = setTimeout(async () => {
      setLoading(true);
      try {
        const params = new URLSearchParams({ q });
        if (country) params.set('country', country);
        const res = await api.get(`/colleges/search?${params.toString()}`);
        setResults(res.data || []);
      } catch (err) {
        setResults([]);
      } finally {
        setLoading(false);
      }
    }, 320);

    return () => clearTimeout(timer);
  }, [query, country, open]);

  const handlePick = (item) => {
    setQuery(item.name);
    setOpen(false);
    onSelect({
      college: item.name,
      college_id: item.college_id,
      college_country: item.country || '',
      college_website: item.website || ''
    });
  };

  const handleClear = () => {
    setQuery('');
    setResults([]);
    onSelect({ college: '', college_id: '', college_country: '', college_website: '' });
  };

  return (
    <div ref={wrapperRef} className="relative space-y-1.5">
      <div className="flex gap-2">
        <div className="relative flex-1">
          <GraduationCap className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
          <input
            type="text"
            value={query}
            onFocus={() => setOpen(true)}
            onChange={(e) => {
              const val = e.target.value;
              setQuery(val);
              setOpen(true);
              onSelect({
                college: val,
                college_id: '',
                college_country: country || '',
                college_website: ''
              });
            }}
            placeholder={placeholder}
            className="studio-input pl-10 pr-9"
          />
          {loading ? (
            <Loader2 className="w-3.5 h-3.5 animate-spin text-cobalt-500 absolute right-3 top-1/2 -translate-y-1/2" />
          ) : query ? (
            <button
              type="button"
              onClick={handleClear}
              className="absolute right-2.5 top-1/2 -translate-y-1/2 studio-muted hover:text-coral-500"
              aria-label="Clear college"
            >
              <X className="w-3.5 h-3.5" />
            </button>
          ) : null}
        </div>
        <select
          value={country}
          onChange={(e) => {
            setCountry(e.target.value);
            if (query.trim().length >= 2) setOpen(true);
          }}
          className="studio-input !w-28 text-xs font-medium"
          title="Filter country"
        >
          <option value="">All</option>
          <option value="India">India</option>
          <option value="United States">USA</option>
          <option value="United Kingdom">UK</option>
          <option value="Canada">Canada</option>
        </select>
      </div>

      {collegeId && (
        <div className="flex items-center gap-1.5 text-[11px] font-mono text-mint-600 dark:text-mint-500">
          <CheckCircle2 className="w-3.5 h-3.5" />
          <span>College ID linked: <strong>{collegeId}</strong></span>
        </div>
      )}

      {open && query.trim().length >= 2 && (
        <div className="absolute left-0 right-0 top-full mt-1.5 z-50 studio-card overflow-hidden max-h-64 overflow-y-auto">
          {loading && results.length === 0 ? (
            <div className="p-4 text-xs studio-muted flex items-center gap-2">
              <Loader2 className="w-4 h-4 animate-spin text-cobalt-500" />
              <span>Searching live universities API...</span>
            </div>
          ) : results.length === 0 ? (
            <div className="p-4 text-xs studio-muted space-y-2">
              <div className="flex items-center gap-2">
                <Search className="w-3.5 h-3.5" />
                <span>No exact match found for &ldquo;{query}&rdquo;.</span>
              </div>
              <button
                type="button"
                onClick={() =>
                  handlePick({
                    name: query.trim(),
                    college_id: query.trim().toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, ''),
                    country: country || '',
                    website: ''
                  })
                }
                className="text-cobalt-500 font-bold hover:underline text-[11px]"
              >
                Use &ldquo;{query.trim()}&rdquo; as my college name →
              </button>
            </div>
          ) : (
            <ul className="divide-y divide-[var(--border-ink)]/15">
              {results.map((item) => (
                <li key={item.college_id + item.name}>
                  <button
                    type="button"
                    onClick={() => handlePick(item)}
                    className="w-full text-left px-3.5 py-2.5 hover:bg-limepulse-400/25 transition-colors flex items-start justify-between gap-3"
                  >
                    <div>
                      <p className="text-xs font-bold leading-snug">{item.name}</p>
                      <p className="text-[11px] studio-muted flex items-center gap-1.5 mt-0.5">
                        <Globe className="w-3 h-3" />
                        <span>{[item.state_province, item.country].filter(Boolean).join(', ')}</span>
                        <span className="font-mono text-[10px] text-cobalt-500">• ID: {item.college_id}</span>
                      </p>
                    </div>
                    <span className="studio-badge bg-paper-soft text-ink dark:bg-ink-panel dark:text-limepulse-400 shrink-0 text-[9px]">
                      {item.source === 'hipolabs_api' ? 'LIVE API' : 'VERIFIED'}
                    </span>
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>
      )}
    </div>
  );
};

export default CollegeAutocomplete;
