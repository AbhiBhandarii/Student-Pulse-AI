import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Activity, Lock, Mail, AlertCircle, ArrowRight, Sparkles } from 'lucide-react';

const LoginPage = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { login, register } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (!email.trim() || !password) {
      setError('Please enter both your email and password.');
      return;
    }
    setLoading(true);
    try {
      await login(email.trim(), password);
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid credentials. Please double-check your email and password.');
    } finally {
      setLoading(false);
    }
  };

  const handleQuickDemo = async () => {
    const demoEmail = 'alex.developer@byteforce.edu';
    const demoPassword = 'Password123!';
    setEmail(demoEmail);
    setPassword(demoPassword);
    setLoading(true);
    setError('');
    try {
      try {
        await login(demoEmail, demoPassword);
      } catch (loginErr) {
        if (loginErr.response?.status === 401) {
          await register({
            name: 'Alex Developer',
            email: demoEmail,
            password: demoPassword,
            college: 'KIET Group of Institutions, Ghaziabad',
            college_id: 'kiet.edu',
            college_country: 'India',
            department: 'CSE',
            degree: 'B.Tech Computer Science',
            semester: 'Semester 6',
            graduation_year: 2026,
            career_interest: 'Java Developer'
          });
        } else {
          throw loginErr;
        }
      }
      navigate('/dashboard');
    } catch (err) {
      setError(err.response?.data?.detail || 'Demo sign-in failed. Confirm the backend is running.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen dot-canvas flex flex-col justify-center py-12 px-4">
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center space-y-3 mb-6">
        <Link to="/" className="inline-flex items-center gap-2.5">
          <div className="w-11 h-11 rounded-2xl bg-limepulse-400 border-[1.5px] border-ink flex items-center justify-center shadow-[3px_3px_0px_#111318]">
            <Activity className="w-6 h-6 text-ink stroke-[2.5]" />
          </div>
          <span className="font-display font-bold text-2xl tracking-tight">StudentPulse AI</span>
        </Link>
        <div>
          <h2 className="text-xl font-display font-bold">Student Sign In</h2>
          <p className="text-xs font-mono studio-muted mt-0.5">Access is free for eligible college students</p>
        </div>
      </div>

      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        <div className="studio-card p-6 sm:p-8 space-y-5">
          {error && (
            <div className="p-3.5 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-xs font-bold mb-1.5">Email Address</label>
              <div className="relative">
                <Mail className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@college.edu" required className="studio-input pl-10" />
              </div>
            </div>

            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label className="block text-xs font-bold">Password</label>
                <Link to="/forgot-password" className="text-[11px] font-bold studio-accent-text hover:underline">
                  Forgot password?
                </Link>
              </div>
              <div className="relative">
                <Lock className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} placeholder="••••••••" required className="studio-input pl-10" />
              </div>
            </div>

            <button type="submit" disabled={loading} className="studio-btn studio-btn-accent w-full py-2.5 px-4 text-xs">
              <span>{loading ? 'Signing in...' : 'Sign In'}</span>
              {!loading && <ArrowRight className="w-4 h-4" />}
            </button>
          </form>

          <div className="pt-4 border-t-[1.5px] border-[var(--border-ink)]/20 space-y-3 text-center">
            <button type="button" onClick={handleQuickDemo} disabled={loading} className="studio-btn w-full py-2.5 px-3 bg-limepulse-400 text-ink text-xs">
              <Sparkles className="w-3.5 h-3.5" />
              <span>Open Demo Student Account</span>
            </button>
            <p className="text-xs studio-muted">
              Don&apos;t have an account?{' '}
              <Link to="/register" className="studio-accent-text font-bold hover:underline">
                Register now
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default LoginPage;
