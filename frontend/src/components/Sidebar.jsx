import React from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import {
  LayoutDashboard,
  UserCheck,
  FileCheck2,
  GitCompare,
  Milestone,
  FolderGit2,
  Sparkles,
  FileText,
  LogOut,
  Activity,
  Sun,
  Moon
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

// Clean, focused navigation: standalone Resources Library & Skill Exchange removed per specification
const navigationItems = [
  { name: 'Dashboard', path: '/dashboard', icon: LayoutDashboard },
  { name: 'My Profile & Peers', path: '/profile', icon: UserCheck },
  { name: 'Assessments (50 Q)', path: '/assessments', icon: FileCheck2, badge: 'CERT', badgeStyle: 'bg-limepulse-400 text-ink' },
  { name: 'AI Skill Gap', path: '/analysis', icon: GitCompare, badge: 'CORE', badgeStyle: 'bg-iris-500 text-white' },
  { name: 'Skill Roadmaps', path: '/roadmap', icon: Milestone },
  { name: 'Projects', path: '/projects', icon: FolderGit2 },
  { name: 'Interview Lab', path: '/interview', icon: Sparkles },
  { name: 'Resume & ATS', path: '/resume', icon: FileText, badge: 'NEW', badgeStyle: 'bg-coral-500 text-white' },
];

const Sidebar = ({ isMobileOpen, onCloseMobile }) => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme, accent, setAccent, ACCENT_PRESETS } = useTheme();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate('/login');
  };

  return (
    <aside
      className={`fixed inset-y-0 left-0 z-40 w-64 bg-[var(--bg-surface)] border-r-[1.5px] border-[var(--border-ink)] flex flex-col justify-between transition-transform duration-300 ease-in-out md:translate-x-0 ${
        isMobileOpen ? 'translate-x-0' : '-translate-x-full'
      }`}
    >
      <div>
        <div className="h-16 flex items-center justify-between px-5 border-b-[1.5px] border-[var(--border-ink)]">
          <div className="flex items-center space-x-2.5">
            <div className="w-9 h-9 rounded-xl bg-limepulse-400 border-[1.5px] border-ink flex items-center justify-center shadow-[2px_2px_0px_#111318]">
              <Activity className="w-5 h-5 text-ink stroke-[2.5]" />
            </div>
            <div>
              <div className="flex items-center gap-1">
                <span className="font-display font-bold text-base tracking-tight">StudentPulse</span>
                <span className="studio-badge text-[9px] px-1.5 py-0" style={{ background: 'var(--accent)', color: 'var(--accent-fg)' }}>AI</span>
              </div>
              <p className="text-[10px] font-mono studio-muted uppercase tracking-wider -mt-0.5">Byte Force Studio</p>
            </div>
          </div>
          {onCloseMobile && (
            <button onClick={onCloseMobile} className="md:hidden studio-muted hover:text-coral-500 p-1 font-bold">✕</button>
          )}
        </div>

        <div className="mx-3.5 my-3 px-3 py-2 rounded-xl bg-ink text-limepulse-400 dark:bg-limepulse-400 dark:text-ink border-[1.5px] border-ink font-mono text-[10px] font-bold tracking-wide text-center">
          EVIDENCE → INSIGHT → ACTION
        </div>

        <nav className="px-3 space-y-1 overflow-y-auto max-h-[calc(100vh-290px)]">
          {navigationItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.path}
                to={item.path}
                onClick={onCloseMobile}
                style={({ isActive }) => (isActive ? { backgroundColor: 'var(--accent)', color: 'var(--accent-fg)' } : undefined)}
                className={({ isActive }) =>
                  `flex items-center justify-between px-3 py-2 rounded-xl text-xs font-bold transition-all border-[1.5px] ${
                    isActive
                      ? 'border-ink shadow-[2.5px_2.5px_0px_var(--shadow-ink)]'
                      : 'border-transparent hover:bg-[var(--bg-subtle)] hover:border-[var(--border-ink)]'
                  }`
                }
              >
                <div className="flex items-center gap-2.5">
                  <Icon className="w-4 h-4" />
                  <span>{item.name}</span>
                </div>
                {item.badge && (
                  <span className={`px-1.5 py-0.5 rounded-full text-[9px] font-mono font-bold border border-ink/70 ${item.badgeStyle}`}>
                    {item.badge}
                  </span>
                )}
              </NavLink>
            );
          })}
        </nav>
      </div>

      {/* Customizable Theme & Accent Controls + User */}
      <div className="p-3.5 border-t-[1.5px] border-[var(--border-ink)] space-y-2.5">
        <div className="flex items-center justify-between gap-2">
          <span className="text-[10px] font-mono uppercase studio-muted font-bold">Accent</span>
          <div className="flex items-center gap-1.5">
            {Object.entries(ACCENT_PRESETS).map(([key, preset]) => (
              <button
                key={key}
                type="button"
                onClick={() => setAccent(key)}
                title={preset.label}
                aria-label={`Use ${preset.label} accent`}
                className={`w-5 h-5 rounded-full border-[1.5px] transition-transform ${
                  accent === key ? 'scale-110 border-[var(--ink)] ring-2 ring-offset-1 ring-offset-[var(--bg-surface)]' : 'border-transparent opacity-75 hover:opacity-100'
                }`}
                style={{ backgroundColor: preset.hex }}
              />
            ))}
          </div>
        </div>

        <button
          onClick={toggleTheme}
          className="w-full py-2 px-3 rounded-xl studio-subtle text-xs font-bold flex items-center justify-between hover:bg-limepulse-400 hover:text-ink transition-colors"
        >
          <span>{theme === 'light' ? 'Light Studio' : 'Dark Obsidian'}</span>
          {theme === 'light' ? <Moon className="w-3.5 h-3.5" /> : <Sun className="w-3.5 h-3.5" />}
        </button>

        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2.5 overflow-hidden">
            <div className="w-9 h-9 rounded-xl border-[1.5px] border-ink flex items-center justify-center font-display font-bold text-xs shrink-0" style={{ background: 'var(--accent)', color: 'var(--accent-fg)' }}>
              {user?.name ? user.name.charAt(0).toUpperCase() : 'S'}
            </div>
            <div className="truncate">
              <p className="text-xs font-bold truncate">{user?.name || 'Student'}</p>
              <p className="text-[10px] font-mono studio-muted truncate">{user?.email || ''}</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            title="Log out"
            className="p-2 rounded-lg studio-subtle hover:bg-coral-500 hover:text-white transition-colors"
          >
            <LogOut className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
    </aside>
  );
};

export default Sidebar;
