import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { Activity, Mail, KeyRound, Lock, CheckCircle2, AlertCircle, ArrowRight } from 'lucide-react';
import api from '../services/api';

const ForgotPasswordPage = ({ initialStep = 'request' }) => {
  const [step, setStep] = useState(initialStep);
  const [email, setEmail] = useState('');
  const [token, setToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleRequestToken = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    setLoading(true);
    try {
      const res = await api.post('/auth/forgot-password', { email: email.trim() });
      setMessage(res.data.message);
      if (res.data.reset_token) {
        setToken(res.data.reset_token);
        setStep('reset');
      }
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not process reset request.');
    } finally {
      setLoading(false);
    }
  };

  const handleReset = async (e) => {
    e.preventDefault();
    setError('');
    setMessage('');
    if (newPassword.length < 6) {
      setError('New password must be at least 6 characters.');
      return;
    }
    if (newPassword !== confirmPassword) {
      setError('Passwords do not match.');
      return;
    }
    setLoading(true);
    try {
      const res = await api.post('/auth/reset-password', {
        token: token.trim(),
        new_password: newPassword
      });
      setMessage(res.data.message);
      setStep('done');
    } catch (err) {
      setError(err.response?.data?.detail || 'Reset failed. Token may be invalid or expired.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen dot-canvas flex flex-col justify-center py-12 px-4">
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center space-y-2 mb-6">
        <Link to="/" className="inline-flex items-center gap-2.5">
          <div className="w-11 h-11 rounded-2xl bg-limepulse-400 border-[1.5px] border-ink flex items-center justify-center shadow-[3px_3px_0px_#111318]">
            <Activity className="w-6 h-6 text-ink stroke-[2.5]" />
          </div>
          <span className="font-display font-bold text-2xl">StudentPulse AI</span>
        </Link>
        <h2 className="text-xl font-display font-bold">Reset Your Password</h2>
        <p className="text-xs studio-muted">Secure token-based recovery flow</p>
      </div>

      <div className="sm:mx-auto sm:w-full sm:max-w-md">
        <div className="studio-card p-6 sm:p-8 space-y-4">
          {error && (
            <div className="p-3 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold flex items-center gap-2">
              <AlertCircle className="w-4 h-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}
          {message && (
            <div className="p-3 rounded-xl bg-mint-100 text-mint-600 border-[1.5px] border-mint-500 text-xs font-semibold flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 shrink-0" />
              <span>{message}</span>
            </div>
          )}

          {step === 'request' && (
            <form onSubmit={handleRequestToken} className="space-y-4">
              <div>
                <label className="block text-xs font-bold mb-1.5">Registered Email Address</label>
                <div className="relative">
                  <Mail className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="email" required value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@college.edu" className="studio-input pl-10" />
                </div>
              </div>
              <button type="submit" disabled={loading} className="studio-btn studio-btn-accent w-full py-2.5 text-xs">
                <span>{loading ? 'Generating Reset Token...' : 'Request Reset Token'}</span>
                <ArrowRight className="w-4 h-4" />
              </button>
              <button type="button" onClick={() => setStep('reset')} className="text-xs studio-muted hover:underline w-full text-center">
                Already have a reset token? Enter it here
              </button>
            </form>
          )}

          {step === 'reset' && (
            <form onSubmit={handleReset} className="space-y-3.5">
              <div>
                <label className="block text-xs font-bold mb-1">Reset Token</label>
                <div className="relative">
                  <KeyRound className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="text" required value={token} onChange={(e) => setToken(e.target.value)} placeholder="Paste reset token" className="studio-input pl-10 font-mono text-[11px]" />
                </div>
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">New Password</label>
                <div className="relative">
                  <Lock className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="password" required value={newPassword} onChange={(e) => setNewPassword(e.target.value)} placeholder="At least 6 characters" className="studio-input pl-10" />
                </div>
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">Confirm New Password</label>
                <div className="relative">
                  <Lock className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="password" required value={confirmPassword} onChange={(e) => setConfirmPassword(e.target.value)} placeholder="Repeat password" className="studio-input pl-10" />
                </div>
              </div>
              <button type="submit" disabled={loading} className="studio-btn bg-limepulse-400 text-ink w-full py-2.5 text-xs">
                <span>{loading ? 'Updating...' : 'Update Password'}</span>
              </button>
            </form>
          )}

          {step === 'done' && (
            <Link to="/login" className="studio-btn studio-btn-accent w-full py-2.5 text-xs">
              <span>Sign In With New Password</span>
              <ArrowRight className="w-4 h-4" />
            </Link>
          )}

          <p className="text-center text-xs studio-muted pt-2">
            <Link to="/login" className="font-bold hover:underline">← Back to Sign In</Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default ForgotPasswordPage;
