import React, { useState } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import CollegeAutocomplete from '../components/CollegeAutocomplete';
import {
  Activity,
  Lock,
  Mail,
  User,
  BookOpen,
  Calendar,
  Compass,
  AlertCircle,
  ArrowRight,
  Building2,
  CheckCircle2
} from 'lucide-react';

const TARGET_ROLES = [
  'Java Developer', 'Python Developer', 'Full Stack Developer', 'Frontend Developer',
  'Backend Developer', 'Data Analyst', 'Data Scientist', 'AI/ML Engineer', 'Software Engineer'
];

const DEPARTMENTS = [
  'CSE', 'IT', 'MCA', 'BCA', 'ECE', 'EEE', 'Mechanical', 'Civil', 'Data Science', 'AI & ML', 'Cybersecurity', 'Other'
];

const RegisterPage = () => {
  const [formData, setFormData] = useState({
    name: '',
    email: '',
    password: '',
    confirm_password: '',
    college: '',
    college_id: '',
    college_country: '',
    college_website: '',
    department: 'CSE',
    degree: 'B.Tech Computer Science',
    semester: 'Semester 6',
    graduation_year: 2026,
    career_interest: 'Java Developer'
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);
  const { register } = useAuth();
  const navigate = useNavigate();

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({ ...prev, [name]: value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');
    if (formData.name.trim().length < 2) {
      setError('Please enter your full name (at least 2 characters).');
      return;
    }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email.trim())) {
      setError('Please enter a valid email address.');
      return;
    }
    if (formData.password.length < 6) {
      setError('Password must be at least 6 characters long.');
      return;
    }
    if (formData.password !== formData.confirm_password) {
      setError('Passwords do not match.');
      return;
    }
    if (!formData.college.trim()) {
      setError('Please select your college or university from the search list.');
      return;
    }

    setLoading(true);
    try {
      const { confirm_password, ...payload } = formData;
      const trimmedCollege = payload.college.trim();
      const computedCollegeId = payload.college_id || trimmedCollege.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');
      await register({
        ...payload,
        college: trimmedCollege,
        college_id: computedCollegeId,
        email: payload.email.trim(),
        name: payload.name.trim(),
        graduation_year: Number.isNaN(parseInt(payload.graduation_year, 10)) ? 2026 : parseInt(payload.graduation_year, 10)
      });
      navigate('/dashboard');
    } catch (err) {
      if (err.response?.status === 409) {
        setError(err.response.data?.detail || 'An account with this email already exists. Please sign in or reset your password.');
      } else {
        setError(err.response?.data?.detail || 'Registration failed. Please verify your details.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen dot-canvas flex flex-col justify-center py-10 px-4">
      <div className="sm:mx-auto sm:w-full sm:max-w-2xl text-center space-y-2 mb-6">
        <Link to="/" className="inline-flex items-center gap-2.5">
          <div className="w-11 h-11 rounded-2xl bg-limepulse-400 border-[1.5px] border-ink flex items-center justify-center shadow-[3px_3px_0px_#111318]">
            <Activity className="w-6 h-6 text-ink stroke-[2.5]" />
          </div>
          <span className="font-display font-bold text-2xl tracking-tight">StudentPulse AI</span>
        </Link>
        <h2 className="text-xl font-display font-bold">Student Account Registration</h2>
        <p className="text-xs font-mono studio-muted inline-flex items-center gap-1.5">
          <CheckCircle2 className="w-3.5 h-3.5 text-mint-500" />
          No subscription required — free for eligible college students
        </p>
      </div>

      <div className="sm:mx-auto sm:w-full sm:max-w-2xl">
        <div className="studio-card p-6 sm:p-8 space-y-5">
          {error && (
            <div className="p-3.5 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold flex items-start gap-2">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <p>{error}</p>
                {error.toLowerCase().includes('already exists') && (
                  <div className="flex gap-3 pt-0.5">
                    <Link to="/login" className="underline font-bold">Sign In →</Link>
                    <Link to="/forgot-password" className="underline font-bold">Reset Password →</Link>
                  </div>
                )}
              </div>
            </div>
          )}

          <form onSubmit={handleSubmit} className="space-y-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-bold mb-1">Full Name *</label>
                <div className="relative">
                  <User className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="text" name="name" value={formData.name} onChange={handleChange} placeholder="Abhishek Bhandari" required className="studio-input pl-10" />
                </div>
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">Student Email *</label>
                <div className="relative">
                  <Mail className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="email" name="email" value={formData.email} onChange={handleChange} placeholder="you@college.edu" required className="studio-input pl-10" />
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-bold mb-1">Password (min 6 chars) *</label>
                <div className="relative">
                  <Lock className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="password" name="password" value={formData.password} onChange={handleChange} placeholder="••••••••" required className="studio-input pl-10" />
                </div>
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">Confirm Password *</label>
                <div className="relative">
                  <Lock className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="password" name="confirm_password" value={formData.confirm_password} onChange={handleChange} placeholder="••••••••" required className="studio-input pl-10" />
                </div>
              </div>
            </div>

            <div>
              <label className="block text-xs font-bold mb-1">
                College / Institution * <span className="font-mono text-[10px] studio-accent-text">(Live Directory API)</span>
              </label>
              <CollegeAutocomplete
                value={formData.college}
                collegeId={formData.college_id}
                onSelect={(selected) => setFormData(prev => ({ ...prev, ...selected }))}
              />
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-bold mb-1">Department / Branch *</label>
                <div className="relative">
                  <Building2 className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <select name="department" value={formData.department} onChange={handleChange} className="studio-input pl-10">
                    {DEPARTMENTS.map(d => <option key={d} value={d}>{d}</option>)}
                  </select>
                </div>
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">Degree / Course</label>
                <div className="relative">
                  <BookOpen className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="text" name="degree" value={formData.degree} onChange={handleChange} placeholder="B.Tech CSE / MCA" className="studio-input pl-10" />
                </div>
              </div>
            </div>

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div>
                <label className="block text-xs font-bold mb-1">Semester</label>
                <select name="semester" value={formData.semester} onChange={handleChange} className="studio-input">
                  {['Semester 1', 'Semester 2', 'Semester 3', 'Semester 4', 'Semester 5', 'Semester 6', 'Semester 7', 'Semester 8'].map(s => (
                    <option key={s} value={s}>{s}</option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">Graduation Year</label>
                <div className="relative">
                  <Calendar className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <input type="number" name="graduation_year" value={formData.graduation_year} onChange={handleChange} min={2024} max={2032} className="studio-input pl-10" />
                </div>
              </div>
              <div>
                <label className="block text-xs font-bold mb-1">Target Role</label>
                <div className="relative">
                  <Compass className="w-4 h-4 studio-muted absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
                  <select name="career_interest" value={formData.career_interest} onChange={handleChange} className="studio-input pl-10">
                    {TARGET_ROLES.map(role => <option key={role} value={role}>{role}</option>)}
                  </select>
                </div>
              </div>
            </div>

            <button type="submit" disabled={loading} className="studio-btn bg-limepulse-400 text-ink w-full py-3 px-4 text-sm mt-2">
              <span>{loading ? 'Creating Student Account...' : 'Create Student Account'}</span>
              {!loading && <ArrowRight className="w-4 h-4" />}
            </button>
          </form>

          <p className="text-center text-xs studio-muted">
            Already registered?{' '}
            <Link to="/login" className="studio-accent-text font-bold hover:underline">
              Sign in here
            </Link>
          </p>
        </div>
      </div>
    </div>
  );
};

export default RegisterPage;
