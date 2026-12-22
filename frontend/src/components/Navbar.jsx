import React from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { Activity, ChevronRight, User, LogOut, Sun, Moon } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useTheme } from '../context/ThemeContext';

const Navbar = () => {
  const { user, logout } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const navigate = useNavigate();

  return (
    <nav className="sticky top-0 z-50 border-b-[1.5px] border-[var(--border-ink)] bg-[var(--bg-canvas)]/92 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          <Link to="/" className="flex items-center space-x-2.5 group">
            <div className="w-10 h-10 rounded-xl bg-limepulse-400 border-[1.5px] border-ink flex items-center justify-center shadow-[3px_3px_0px_#111318] group-hover:-rotate-6 transition-transform">
              <Activity className="w-5 h-5 text-ink stroke-[2.5]" />
            </div>
            <div>
              <div className="flex items-center gap-1.5">
                <span className="font-display font-bold text-lg tracking-tight">StudentPulse</span>
                <span className="studio-badge text-[9px] px-1.5 py-0" style={{ background: 'var(--accent)', color: 'var(--accent-fg)' }}>AI</span>
              </div>
              <span className="text-[10px] font-mono studio-muted uppercase tracking-wider block -mt-1">
                By Byte Force
              </span>
            </div>
          </Link>

          <div className="hidden md:flex items-center gap-7 text-xs font-bold uppercase tracking-wider font-mono">
            <a href="#philosophy" className="hover:opacity-75 transition-opacity">Philosophy</a>
            <a href="#how-it-works" className="hover:opacity-75 transition-opacity">Workflow</a>
            <a href="#features" className="hover:opacity-75 transition-opacity">Modules</a>
          </div>

          <div className="flex items-center gap-2.5">
            <button
              onClick={toggleTheme}
              className="p-2 rounded-xl studio-subtle hover:bg-limepulse-400 hover:text-ink transition-colors"
              title="Toggle Light / Dark theme"
              aria-label="Toggle theme"
            >
              {theme === 'light' ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
            </button>

            {user ? (
              <div className="flex items-center gap-2">
                <Link to="/dashboard" className="studio-btn studio-btn-accent px-3.5 py-2 text-xs">
                  <User className="w-3.5 h-3.5" />
                  <span>Dashboard</span>
                </Link>
                <button
                  onClick={() => {
                    logout();
                    navigate('/');
                  }}
                  className="p-2 rounded-xl studio-subtle hover:bg-coral-500 hover:text-white transition-colors"
                  title="Logout"
                >
                  <LogOut className="w-4 h-4" />
                </button>
              </div>
            ) : (
              <div className="flex items-center gap-2">
                <Link to="/login" className="px-3 py-2 text-xs font-bold hover:opacity-75 transition-opacity">
                  Sign In
                </Link>
                <Link to="/register" className="studio-btn bg-limepulse-400 text-ink px-4 py-2 text-xs">
                  <span>Student Registration</span>
                  <ChevronRight className="w-4 h-4" />
                </Link>
              </div>
            )}
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
