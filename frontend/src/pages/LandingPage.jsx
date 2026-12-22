import React from 'react';
import { Link } from 'react-router-dom';
import Navbar from '../components/Navbar';
import {
  ArrowRight,
  Users,
  Youtube,
  GitCompare,
  FileCheck2,
  Milestone,
  Sparkles,
  FileText,
  GraduationCap,
  CheckCircle2,
  Compass
} from 'lucide-react';

const LandingPage = () => {
  return (
    <div className="min-h-screen dot-canvas">
      <Navbar />

      <section className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pt-12 pb-20 md:pt-20 md:pb-24">
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center">
          <div className="lg:col-span-7 space-y-6">
            <div className="flex flex-wrap items-center gap-2">
              <span className="studio-badge bg-limepulse-400 text-ink">
                <GraduationCap className="w-3.5 h-3.5" />
                ELIGIBLE STUDENT ACCESS — NO COST
              </span>
              <span className="studio-badge bg-[var(--bg-surface)]">
                EVIDENCE → INSIGHT → ACTION
              </span>
            </div>

            <h1 className="text-4xl sm:text-6xl font-display font-bold leading-[1.03] tracking-tight">
              Discover Your Skills.{' '}
              <span className="inline-block px-3 py-0.5 bg-limepulse-400 text-ink border-[2px] border-ink rounded-2xl -rotate-1 shadow-[4px_4px_0px_#111318]">
                Verify Mastery.
              </span>{' '}
              Grow With Your{' '}
              <span className="studio-accent-text underline decoration-4 decoration-coral-500 underline-offset-4">
                Department.
              </span>
            </h1>

            <p className="text-base sm:text-lg studio-muted max-w-2xl leading-relaxed">
              Built for college students at zero cost. Register with your real institution and department, earn 50-question assessment certificates, follow <strong className="text-[var(--ink)]">roadmap.sh-style</strong> trees with embedded YouTube playlists, swap skills with classmates, and audit your resume for ATS.
            </p>

            <div className="flex flex-wrap items-center gap-3.5 pt-2">
              <Link to="/register" className="studio-btn studio-btn-accent px-7 py-3.5 text-sm">
                <span>Register as a Student</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
              <Link to="/login" className="studio-btn bg-[var(--bg-surface)] text-[var(--ink)] px-7 py-3.5 text-sm">
                <span>Sign In</span>
              </Link>
            </div>

            <div className="flex flex-wrap items-center gap-x-6 gap-y-2 pt-2 text-xs font-mono studio-muted">
              <span className="flex items-center gap-1.5"><CheckCircle2 className="w-4 h-4 text-mint-500" /> 50-Question Certified Tests</span>
              <span className="flex items-center gap-1.5"><CheckCircle2 className="w-4 h-4 text-coral-500" /> Embedded YouTube + Docs</span>
              <span className="flex items-center gap-1.5"><CheckCircle2 className="w-4 h-4 text-iris-500" /> Resume Builder & ATS</span>
            </div>
          </div>

          <div className="lg:col-span-5 grid grid-cols-2 gap-4">
            <div className="col-span-2 studio-card p-5 bg-ink text-white dark:bg-limepulse-400 dark:text-ink space-y-3 animate-float-slow">
              <div className="flex items-center justify-between">
                <span className="studio-badge bg-limepulse-400 text-ink dark:bg-ink dark:text-limepulse-400">
                  <Users className="w-3 h-3" /> PEER SKILL-SWAP
                </span>
                <span className="font-mono text-[11px] opacity-80">Same College + Branch</span>
              </div>
              <p className="font-display font-bold text-lg leading-snug">
                Want to learn Java? Instantly match with peers in your department who already know it.
              </p>
              <div className="flex flex-wrap gap-1.5">
                {['Skills I Have', 'Skills I Want', 'Connect'].map((d) => (
                  <span key={d} className="px-2.5 py-0.5 rounded-full text-[10px] font-mono font-bold border border-current/40">{d}</span>
                ))}
              </div>
            </div>

            <div className="studio-card p-4 bg-coral-500 text-white space-y-2">
              <Youtube className="w-6 h-6" />
              <p className="font-display font-bold text-base leading-tight">Curated Inside Roadmaps</p>
              <p className="text-[11px] opacity-90">Gate Smashers, CodeWithHarry, Coder Army &amp; Apna College.</p>
            </div>

            <div className="studio-card p-4 bg-iris-500 text-white space-y-2">
              <FileText className="w-6 h-6" />
              <p className="font-display font-bold text-base leading-tight">Resume &amp; ATS Audit</p>
              <p className="text-[11px] opacity-90">Auto-populated from your profile, projects &amp; certificates.</p>
            </div>
          </div>
        </div>
      </section>

      <section id="philosophy" className="border-y-[1.5px] border-[var(--border-ink)] bg-ink text-white dark:bg-limepulse-400 dark:text-ink py-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 grid grid-cols-1 md:grid-cols-3 gap-6">
          {[
            { num: '01', title: 'EVIDENCE', text: 'Real profile data, projects with source links, 50-question tests (40/50 to pass), and 10-Q HARD checks.' },
            { num: '02', title: 'INSIGHT', text: 'Monthly & yearly progress charts, AI skill gap audits, and ATS resume keyword analysis.' },
            { num: '03', title: 'ACTION', text: 'roadmap.sh-style node paths, embedded YouTube playlists, peer skill-swaps, and mock interviews.' },
          ].map((item) => (
            <div key={item.num} className="flex gap-4 items-start">
              <span className="font-mono font-bold text-2xl text-limepulse-400 dark:text-ink">{item.num}</span>
              <div>
                <h3 className="font-display font-bold text-lg">{item.title}</h3>
                <p className="text-xs opacity-80 leading-relaxed mt-1">{item.text}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      <section id="features" className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-20 space-y-10">
        <div id="how-it-works">
          <span className="studio-badge bg-[var(--bg-surface)] mb-2">ALL-IN-ONE STUDENT PLATFORM</span>
          <h2 className="text-3xl sm:text-4xl font-display font-bold">Everything integrated where you need it.</h2>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5">
          {[
            { icon: FileCheck2, title: '50-Question Certified Tests', desc: 'Randomized every attempt. Score 40/50+ for a shareable Pass Certificate on LinkedIn & X — or an encouraging retry card.', bg: 'bg-limepulse-400 text-ink' },
            { icon: GitCompare, title: 'AI Skill Gap + 10-Q Hard Check', desc: 'Moving a skill to Strong Skills requires passing a 10-question Hard mastery check highlighting weak subtopics.', bg: 'bg-iris-500 text-white' },
            { icon: Milestone, title: 'roadmap.sh-Style Skill Trees', desc: 'Visual interactive step nodes with Docs and YouTube Data API playlists embedded directly inside each node.', bg: 'bg-cobalt-500 text-white' },
            { icon: Sparkles, title: 'Adaptive Interview Lab', desc: 'Tailored by years of experience, dynamic follow-ups, optional webcam presence alerts & grammar report.', bg: 'bg-mint-500 text-ink' },
            { icon: Compass, title: 'Tiered Project Ideas', desc: 'Ambitious Beginner, Intermediate/Medium, and Advanced blueprints explaining exactly why building each helps.', bg: 'bg-coral-500 text-white' },
            { icon: FileText, title: 'Resume Builder & ATS Checker', desc: 'Auto-populates from StudentPulse data and scores pasted or uploaded resumes with keyword suggestions.', bg: 'bg-ink text-limepulse-400' },
          ].map((c, idx) => {
            const Icon = c.icon;
            return (
              <div key={idx} className="studio-card studio-card-hover p-6 space-y-3.5">
                <div className={`w-11 h-11 rounded-2xl border-[1.5px] border-ink flex items-center justify-center ${c.bg}`}>
                  <Icon className="w-5 h-5" />
                </div>
                <h3 className="font-display font-bold text-lg">{c.title}</h3>
                <p className="text-xs studio-muted leading-relaxed">{c.desc}</p>
              </div>
            );
          })}
        </div>
      </section>

      <footer className="border-t-[1.5px] border-[var(--border-ink)] bg-[var(--bg-surface)] py-8 text-xs studio-muted">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-center justify-between gap-3">
          <span><strong className="text-[var(--ink)]">StudentPulse AI</strong> — Team Byte Force • Open at no cost for eligible students</span>
          <div className="flex items-center gap-5 font-mono text-[11px]">
            <Link to="/login" className="hover:opacity-75">Sign In</Link>
            <Link to="/register" className="hover:opacity-75">Register</Link>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;
