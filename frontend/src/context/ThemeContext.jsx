import React, { createContext, useContext, useState, useEffect } from 'react';

const ThemeContext = createContext(null);

export const ACCENT_PRESETS = {
  cobalt: { label: 'Cobalt', hex: '#2B4BFF', fg: '#FFFFFF' },
  violet: { label: 'Violet', hex: '#7B4DFF', fg: '#FFFFFF' },
  teal:   { label: 'Teal',   hex: '#009678', fg: '#FFFFFF' },
  coral:  { label: 'Coral',  hex: '#E6421F', fg: '#FFFFFF' },
};

export const ThemeProvider = ({ children }) => {
  const [theme, setTheme] = useState(() => {
    try {
      return localStorage.getItem('studentpulse_theme') || 'light';
    } catch {
      return 'light';
    }
  });

  const [accent, setAccent] = useState(() => {
    try {
      return localStorage.getItem('studentpulse_accent') || 'cobalt';
    } catch {
      return 'cobalt';
    }
  });

  useEffect(() => {
    const root = document.documentElement;
    if (theme === 'dark') {
      root.classList.add('dark');
    } else {
      root.classList.remove('dark');
    }
    try {
      localStorage.setItem('studentpulse_theme', theme);
    } catch { /* ignore */ }
  }, [theme]);

  useEffect(() => {
    const preset = ACCENT_PRESETS[accent] || ACCENT_PRESETS.cobalt;
    document.documentElement.style.setProperty('--accent', preset.hex);
    document.documentElement.style.setProperty('--accent-fg', preset.fg);
    try {
      localStorage.setItem('studentpulse_accent', accent);
    } catch { /* ignore */ }
  }, [accent]);

  const toggleTheme = () => setTheme(prev => (prev === 'light' ? 'dark' : 'light'));

  return (
    <ThemeContext.Provider value={{ theme, setTheme, toggleTheme, accent, setAccent, ACCENT_PRESETS }}>
      {children}
    </ThemeContext.Provider>
  );
};

export const useTheme = () => {
  const ctx = useContext(ThemeContext);
  if (!ctx) throw new Error('useTheme must be used within ThemeProvider');
  return ctx;
};
