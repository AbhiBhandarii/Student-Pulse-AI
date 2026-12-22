import React, { useState, useEffect, useRef } from 'react';
import {
  Sparkles,
  HelpCircle,
  CheckCircle2,
  AlertCircle,
  Send,
  Camera,
  CameraOff,
  FileBarChart2,
  ArrowRight,
  Eye
} from 'lucide-react';
import api from '../services/api';

const TARGET_ROLES = [
  'Java Developer', 'Python Developer', 'Full Stack Developer', 'Frontend Developer',
  'Backend Developer', 'Software Engineer'
];

const EXPERIENCE_LEVELS = [
  '0 (Student / Fresher)',
  '0-1 yrs (Intern / New Grad)',
  '1-3 yrs (Junior / SDE-1)',
  '3-5 yrs (Mid-Level)',
  '5+ yrs (Senior)'
];

const CATEGORIES = ['Technical Interview', 'Programming', 'DSA', 'Database', 'OOP', 'Project Discussion', 'HR Interview'];

const InterviewPage = () => {
  const [selectedRole, setSelectedRole] = useState('Java Developer');
  const [experience, setExperience] = useState(EXPERIENCE_LEVELS[0]);
  const [category, setCategory] = useState('Technical Interview');
  const [currentQuestion, setCurrentQuestion] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [sessionAnswers, setSessionAnswers] = useState([]);
  const [studentAnswer, setStudentAnswer] = useState('');
  const [showHint, setShowHint] = useState(false);
  const [evaluation, setEvaluation] = useState(null);
  const [commReport, setCommReport] = useState(null);
  const [evaluating, setEvaluating] = useState(false);
  const [loading, setLoading] = useState(false);

  // Webcam presence monitoring state
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const prevFrameRef = useRef(null);
  const idleTicksRef = useRef(0);
  const [camActive, setCamActive] = useState(false);
  const [camError, setCamError] = useState('');
  const [presenceAlert, setPresenceAlert] = useState('');

  const startSession = async () => {
    setLoading(true);
    setEvaluation(null);
    setCommReport(null);
    setSessionId(null);
    setSessionAnswers([]);
    setStudentAnswer('');
    setShowHint(false);
    try {
      const res = await api.post('/interview/generate', {
        target_role: selectedRole,
        category,
        difficulty: experience
      });
      if (res.data?.length > 0) setCurrentQuestion(res.data[0]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    startSession();
    return () => stopWebcam();
  }, [selectedRole, experience, category]);

  const stopWebcam = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach(t => t.stop());
      streamRef.current = null;
    }
    setCamActive(false);
    setPresenceAlert('');
    prevFrameRef.current = null;
    idleTicksRef.current = 0;
  };

  const toggleWebcam = async () => {
    if (camActive) {
      stopWebcam();
      return;
    }
    setCamError('');
    if (!navigator.mediaDevices?.getUserMedia) {
      setCamError('Webcam API is not supported in this browser.');
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      streamRef.current = stream;
      setCamActive(true);
      setTimeout(() => {
        if (videoRef.current) videoRef.current.srcObject = stream;
      }, 50);
    } catch {
      setCamError('Camera permission denied or unavailable. You can still practice normally.');
    }
  };

  // Lightweight client-side presence/focus monitor (no external ML download required)
  useEffect(() => {
    if (!camActive) return;
    const interval = setInterval(() => {
      const video = videoRef.current;
      const canvas = canvasRef.current;
      if (!video || !canvas || video.readyState < 2) return;
      const ctx = canvas.getContext('2d', { willReadFrequently: true });
      canvas.width = 64;
      canvas.height = 48;
      ctx.drawImage(video, 0, 0, 64, 48);
      const data = ctx.getImageData(0, 0, 64, 48).data;

      // Brightness check (camera covered / turned away)
      let brightSum = 0;
      let diffSum = 0;
      for (let i = 0; i < data.length; i += 16) {
        const lum = 0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2];
        brightSum += lum;
        if (prevFrameRef.current) {
          diffSum += Math.abs(lum - prevFrameRef.current[i / 16]);
        }
      }
      const samples = Math.ceil(data.length / 16);
      const avgLum = brightSum / samples;
      const avgDiff = prevFrameRef.current ? diffSum / samples : 10;

      const snapshot = new Float32Array(samples);
      for (let i = 0; i < data.length; i += 16) {
        snapshot[i / 16] = 0.299 * data[i] + 0.587 * data[i + 1] + 0.114 * data[i + 2];
      }
      prevFrameRef.current = snapshot;

      if (avgLum < 16) {
        setPresenceAlert('Gentle reminder: Your camera appears dark or covered — please stay in frame.');
      } else if (avgDiff < 0.35) {
        idleTicksRef.current += 1;
        if (idleTicksRef.current >= 4) {
          setPresenceAlert('Gentle reminder: Are you still there? Stay centered and focused for interview posture!');
        }
      } else {
        idleTicksRef.current = 0;
        setPresenceAlert('');
      }
    }, 2500);
    return () => clearInterval(interval);
  }, [camActive]);

  const handleEvaluate = async (e) => {
    e.preventDefault();
    if (!studentAnswer.trim() || !currentQuestion) return;
    setEvaluating(true);
    try {
      const res = await api.post('/interview/evaluate', {
        session_id: sessionId,
        target_role: selectedRole,
        category,
        difficulty: experience,
        question: currentQuestion.question,
        student_answer: studentAnswer
      });
      setSessionId(res.data.session_id);
      setEvaluation(res.data);
      setSessionAnswers(prev => [...prev, { question: currentQuestion.question, student_answer: studentAnswer }]);
    } finally {
      setEvaluating(false);
    }
  };

  const handleNextDynamicQuestion = () => {
    if (evaluation?.next_question) {
      setCurrentQuestion(evaluation.next_question);
      setStudentAnswer('');
      setEvaluation(null);
      setShowHint(false);
    }
  };

  const handleFinishSessionReport = async () => {
    if (sessionAnswers.length === 0) return;
    const res = await api.post('/interview/session-report', {
      experience,
      answers: sessionAnswers
    });
    setCommReport(res.data);
  };

  return (
    <div className="space-y-6 animate-fade-up">
      <div className="studio-card p-6 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1">
          <span className="studio-badge bg-mint-500 text-ink"><Sparkles className="w-3 h-3" /> ADAPTIVE FOLLOW-UPS + GRAMMAR REPORT</span>
          <h2 className="text-2xl font-display font-bold">Interview Prep Simulator</h2>
          <p className="text-xs studio-muted max-w-2xl">
            Tailored by <strong>years/level of experience</strong> with dynamic follow-up questions based on your answers, optional webcam focus alerts, and an end-of-session communication clarity report.
          </p>
        </div>

        <button onClick={toggleWebcam} className={`studio-btn px-4 py-2 text-xs shrink-0 ${camActive ? 'bg-coral-500 text-white' : 'bg-[var(--bg-subtle)]'}`}>
          {camActive ? <><CameraOff className="w-4 h-4" /> Stop Camera Monitor</> : <><Camera className="w-4 h-4" /> Enable Presence Cam</>}
        </button>
      </div>

      {camError && (
        <div className="p-3 rounded-xl bg-coral-100 text-coral-600 border-[1.5px] border-coral-500 text-xs font-semibold">{camError}</div>
      )}

      {presenceAlert && (
        <div className="p-3.5 rounded-xl bg-limepulse-400 text-ink border-[1.5px] border-ink text-xs font-bold flex items-center gap-2">
          <Eye className="w-4 h-4 shrink-0" />
          <span>{presenceAlert}</span>
        </div>
      )}

      {/* Selectors: Role, Years/Level of Experience, Category */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 studio-card p-4">
        <div>
          <label className="block text-[10px] font-mono uppercase studio-muted font-bold mb-1">Target Role</label>
          <select value={selectedRole} onChange={(e) => setSelectedRole(e.target.value)} className="studio-input">
            {TARGET_ROLES.map(r => <option key={r} value={r}>{r}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-[10px] font-mono uppercase studio-muted font-bold mb-1">Years / Level of Experience</label>
          <select value={experience} onChange={(e) => setExperience(e.target.value)} className="studio-input">
            {EXPERIENCE_LEVELS.map(lv => <option key={lv} value={lv}>{lv}</option>)}
          </select>
        </div>
        <div>
          <label className="block text-[10px] font-mono uppercase studio-muted font-bold mb-1">Category</label>
          <select value={category} onChange={(e) => setCategory(e.target.value)} className="studio-input">
            {CATEGORIES.map(c => <option key={c} value={c}>{c}</option>)}
          </select>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 items-start">
        {/* Main Interview Workspace */}
        <div className={`${camActive ? 'lg:col-span-8' : 'lg:col-span-12'} studio-card p-6 space-y-5`}>
          {loading ? (
            <div className="py-12 text-center text-xs font-mono studio-muted">Preparing tailored question...</div>
          ) : currentQuestion && (
            <>
              <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
                <span className="studio-badge bg-[var(--bg-subtle)]">{currentQuestion.category} • {currentQuestion.difficulty}</span>
                <button onClick={() => setShowHint(!showHint)} className="studio-accent-text font-bold inline-flex items-center gap-1 hover:underline">
                  <HelpCircle className="w-3.5 h-3.5" /> {showHint ? 'Hide Hint' : 'Show Hint'}
                </button>
              </div>

              <h3 className="text-lg font-display font-bold leading-snug">{currentQuestion.question}</h3>

              {showHint && (
                <div className="p-3.5 rounded-xl bg-limepulse-400/25 border-[1.5px] border-ink/20 text-xs">
                  <strong>Hint:</strong> {currentQuestion.hint}
                </div>
              )}

              <form onSubmit={handleEvaluate} className="space-y-3">
                <textarea
                  rows={5}
                  value={studentAnswer}
                  onChange={(e) => setStudentAnswer(e.target.value)}
                  placeholder="Write your spoken-style answer here..."
                  required
                  className="studio-input leading-relaxed"
                />
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <span className="text-[11px] font-mono studio-muted">
                    Answers this session: {sessionAnswers.length} • Words: {studentAnswer.trim() ? studentAnswer.trim().split(/\s+/).length : 0}
                  </span>
                  <div className="flex gap-2">
                    <button type="submit" disabled={evaluating || !studentAnswer.trim()} className="studio-btn studio-btn-accent px-5 py-2 text-xs">
                      <Send className="w-3.5 h-3.5" /> {evaluating ? 'Evaluating...' : 'Submit Answer'}
                    </button>
                    {sessionAnswers.length > 0 && (
                      <button type="button" onClick={handleFinishSessionReport} className="studio-btn bg-limepulse-400 text-ink px-4 py-2 text-xs">
                        <FileBarChart2 className="w-3.5 h-3.5" /> End Session &amp; Grammar Report
                      </button>
                    )}
                  </div>
                </div>
              </form>

              {evaluation && (
                <div className="pt-5 border-t border-dashed border-[var(--border-ink)]/25 space-y-3 text-xs">
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <span className="studio-badge bg-mint-500 text-ink text-xs px-3 py-1">Rubric Score: {evaluation.score}/100</span>
                    {evaluation.next_question && (
                      <button onClick={handleNextDynamicQuestion} className="studio-btn bg-limepulse-400 text-ink px-4 py-2 text-xs">
                        <span>Next Dynamic Follow-Up</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </button>
                    )}
                  </div>
                  <p className="p-3 rounded-xl studio-subtle"><strong>Feedback:</strong> {evaluation.feedback}</p>
                  <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                    <p className="p-3 rounded-xl bg-mint-100/60 dark:bg-mint-500/10 border border-mint-500"><strong>Strengths:</strong> {evaluation.strengths}</p>
                    <p className="p-3 rounded-xl bg-coral-100/60 dark:bg-coral-500/10 border border-coral-500"><strong>Missing:</strong> {evaluation.missing_concepts}</p>
                  </div>
                  <p className="p-3 rounded-xl studio-subtle"><strong>Suggested Improvement:</strong> {evaluation.improved_answer}</p>
                </div>
              )}
            </>
          )}
        </div>

        {/* Optional Live Presence Monitor Preview */}
        {camActive && (
          <div className="lg:col-span-4 studio-card p-4 space-y-2.5">
            <div className="flex items-center justify-between">
              <span className="studio-badge bg-mint-500 text-ink text-[9px]">CAM MONITOR ON</span>
              <span className="text-[10px] font-mono studio-muted">Local only</span>
            </div>
            <video ref={videoRef} autoPlay muted playsInline className="w-full rounded-xl border-[1.5px] border-[var(--border-ink)] bg-black aspect-video object-cover" />
            <canvas ref={canvasRef} className="hidden" />
            <p className="text-[10px] studio-muted leading-snug">
              Video never leaves your browser. Used solely for gentle out-of-frame/posture reminders during practice.
            </p>
          </div>
        )}
      </div>

      {/* End-of-Session Grammar & Communication Clarity Report */}
      {commReport && (
        <div className="studio-card p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <span className="studio-badge bg-iris-500 text-white mb-1">END-OF-SESSION REPORT</span>
              <h3 className="font-display font-bold text-xl">Grammar &amp; Communication Clarity</h3>
            </div>
            <span className="studio-badge bg-limepulse-400 text-ink text-sm px-4 py-1.5">
              Overall: {commReport.overall_score}/100
            </span>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-center">
            <div className="p-3 rounded-xl studio-subtle"><p className="font-display font-bold text-2xl">{commReport.clarity_score}</p><p className="text-[10px] font-mono studio-muted">Clarity</p></div>
            <div className="p-3 rounded-xl studio-subtle"><p className="font-display font-bold text-2xl">{commReport.grammar_score}</p><p className="text-[10px] font-mono studio-muted">Grammar</p></div>
            <div className="p-3 rounded-xl studio-subtle"><p className="font-display font-bold text-2xl">{commReport.total_words}</p><p className="text-[10px] font-mono studio-muted">Total Words</p></div>
            <div className="p-3 rounded-xl studio-subtle"><p className="font-display font-bold text-2xl">{commReport.avg_sentence_length}</p><p className="text-[10px] font-mono studio-muted">Avg Words/Sent</p></div>
          </div>

          {commReport.filler_words_detected?.length > 0 && (
            <div className="p-3.5 rounded-xl bg-coral-100/60 dark:bg-coral-500/10 border border-coral-500 text-xs">
              <strong>Filler words spotted:</strong>{' '}
              {commReport.filler_words_detected.map(f => `"${f.word}" (${f.count}x)`).join(', ')}
            </div>
          )}

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div className="p-4 studio-card-soft space-y-1.5">
              <span className="font-mono font-bold uppercase text-[10px]">Grammar &amp; Mechanics</span>
              <ul className="list-disc list-inside space-y-1">{commReport.grammar_notes.map((g, i) => <li key={i}>{g}</li>)}</ul>
            </div>
            <div className="p-4 studio-card-soft space-y-1.5">
              <span className="font-mono font-bold uppercase text-[10px]">Actionable Tips to Improve</span>
              <ul className="list-disc list-inside space-y-1">{commReport.improvement_tips.map((t, i) => <li key={i}>{t}</li>)}</ul>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default InterviewPage;
