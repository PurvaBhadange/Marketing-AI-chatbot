import React from 'react';

/**
 * DynamicAvatar:
 * High-performance, animated avatar replacing the static icon.
 * Plays the user's custom animation video with GIF fallback and dynamic
 * glow effects responding to bot state (idle vs. generating).
 */
export default function DynamicAvatar({ size = 'md', isGenerating = false, className = '' }) {
  const sizeMap = {
    xs: 'w-6 h-6',
    sm: 'w-8 h-8',
    md: 'w-10 h-10',
    lg: 'w-14 h-14',
    xl: 'w-20 h-20'
  };

  const containerSize = sizeMap[size] || sizeMap.md;

  return (
    <div className={`relative inline-flex items-center justify-center shrink-0 ${containerSize} ${className}`}>
      {/* Outer ambient glow ring when generating */}
      {isGenerating && (
        <span className="absolute -inset-1 rounded-2xl bg-gradient-to-r from-blue-500 via-indigo-500 to-purple-500 opacity-75 blur-sm animate-pulse" />
      )}

      {/* Main avatar container */}
      <div className={`relative w-full h-full rounded-xl overflow-hidden bg-slate-900 border ${
        isGenerating ? 'border-indigo-400 ring-2 ring-indigo-400/40' : 'border-slate-200/80 shadow-xs'
      } flex items-center justify-center group transition-all duration-300`}>
        {/* Animated video player */}
        <video
          src="/bot_avatar.mp4"
          poster="/bot_avatar_poster.png"
          autoPlay
          loop
          muted
          playsInline
          className="w-full h-full object-cover object-center scale-105 group-hover:scale-110 transition-transform duration-300 pointer-events-none"
          onError={(e) => {
            // Fallback to GIF if video fails to load
            e.currentTarget.style.display = 'none';
            if (e.currentTarget.nextElementSibling) {
              e.currentTarget.nextElementSibling.style.display = 'block';
            }
          }}
        />

        {/* Fallback animated GIF */}
        <img
          src="/bot_avatar.gif"
          alt="AI Assistant Avatar"
          className="w-full h-full object-cover object-center hidden"
          loading="lazy"
        />

        {/* Subtle glass reflection highlight */}
        <div className="absolute inset-0 bg-gradient-to-tr from-transparent via-white/10 to-white/20 pointer-events-none" />
      </div>

      {/* Online indicator beacon */}
      <span className="absolute -bottom-0.5 -right-0.5 flex h-3 w-3">
        {isGenerating ? (
          <>
            <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-indigo-400 opacity-75"></span>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-indigo-500 border-2 border-white"></span>
          </>
        ) : (
          <>
            <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500 border-2 border-white shadow-xs"></span>
          </>
        )}
      </span>
    </div>
  );
}
