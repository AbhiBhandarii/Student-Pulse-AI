import React, { useState, useEffect } from 'react';
import { Outlet, useLocation, Link } from 'react-router-dom';
import Sidebar from '../components/Sidebar';
import { Menu, Sparkles, FileText } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';

const routeTitles = {
  '/dashboard': 'Dashboard & My Skills',
  '/profile': 'My Profile & Peer Connections',
  '/assessments': 'Dynamic Skill Assessments (50 Q)',
  '/analysis': 'AI Skill Gap & Mastery Check',
  '/roadmap': 'Interactive Skill Roadmaps',
  '/projects': 'Recommended Project Blueprints',
  '/interview': 'Interview Prep Simulator',
  '/resume': 'Resume Builder & ATS Checker'
};

const DashboardLayout = () => {
  const [isMobileOpen, setIsMobileOpen] = useState(false);
  const [healthStatus, setHealthStatus] = useState({ ai_status: 'Checking...', status: 'ok' });
  const location = useLocation();
  const { user } = useAuth();

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const res = await api.get('/health');
        setHealthStatus(res.data);
      } catch {
        setHealthStatus({ ai_status: 'Rule-based Fallback Active', status: 'fallback' });
      }
    };
    fetchHealth();
  }, []);

  const pageTitle = location.pathname.startsWith('/peers/')
    ? 'Public Peer Student Profile'
    : (routeTitles[location.pathname] || 'StudentPulse AI');

  return (
    <div className="min-h-screen dot-canvas flex">
      <Sidebar isMobileOpen={isMobileOpen} onCloseMobile={() => setIsMobileOpen(false)} />

      <div className="flex-1 md:pl-64 flex flex-col min-h-screen">
        <header className="h-16 border-b-[1.5px] border-[var(--border-ink)] bg-[var(--bg-surface)]/92 backdrop-blur-md sticky top-0 z-30 px-4 sm:px-6 flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <button onClick={() => setIsMobileOpen(true)} className="md:hidden p-2 rounded-xl studio-subtle" aria-label="Open menu">
              <Menu className="w-5 h-5" />
            </button>
            <div className="truncate">
              <h1 className="text-base sm:text-lg font-display font-bold tracking-tight truncate">{pageTitle}</h1>
              <p className="hidden sm:block text-[11px] font-mono studio-muted">
                StudentPulse AI • Team Byte Force
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2.5 shrink-0">
            <div className="hidden xl:flex items-center gap-2 px-3 py-1 rounded-full studio-subtle text-[11px] font-mono">
              <span className="w-2 h-2 rounded-full bg-mint-500 animate-pulse" />
              <span className="truncate max-w-[230px]">{healthStatus.ai_status}</span>
            </div>

            <Link to="/resume" className="hidden sm:inline-flex studio-btn bg-[var(--bg-subtle)] px-3 py-1.5 text-xs">
              <FileText className="w-3.5 h-3.5" />
              <span>Resume ATS</span>
            </Link>

            <Link to="/assessments" className="hidden sm:inline-flex studio-btn studio-btn-accent px-3 py-1.5 text-xs">
              <Sparkles className="w-3.5 h-3.5" />
              <span>50-Q Test</span>
            </Link>

            <Link
              to={`/peers/${user?.id || ''}`}
              title="View my public peer profile"
              className="w-8 h-8 rounded-xl border-[1.5px] border-ink flex items-center justify-center text-xs font-bold shrink-0"
              style={{ background: 'var(--accent)', color: 'var(--accent-fg)' }}
            >
              {user?.name ? user.name.charAt(0).toUpperCase() : 'U'}
            </Link>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-7xl mx-auto w-full">
          <Outlet />
        </main>

        <footer className="border-t-[1.5px] border-[var(--border-ink)] bg-[var(--bg-surface)] py-3.5 px-6 text-xs studio-muted flex flex-col sm:flex-row items-center justify-between gap-2">
          <span><strong className="text-[var(--ink)]">StudentPulse AI</strong> • Free access for eligible students • Team <strong>Byte Force</strong></span>
          <span className="font-mono text-[11px]">Evidence → Insight → Action</span>
        </footer>
      </div>
    </div>
  );
};

export default DashboardLayout;
