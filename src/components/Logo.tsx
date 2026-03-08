import React from 'react';

const Logo = ({ className = "w-12 h-12" }: { className?: string }) => {
  return (
    <svg viewBox="0 0 100 100" className={className} fill="none" xmlns="http://www.w3.org/2000/svg">
      {/* Outer Circle - Black/Dark Teal */}
      <circle cx="50" cy="50" r="45" stroke="currentColor" strokeWidth="4" className="text-primary" />

      {/* "V" part */}
      <path
        d="M25 35 L50 75 L75 35"
        stroke="currentColor"
        strokeWidth="6"
        strokeLinecap="round"
        strokeLinejoin="round"
        className="text-primary"
      />

      {/* "P" part - overlapping in Gold */}
      <path
        d="M50 40 C65 40 75 45 75 55 C75 65 65 70 50 70 L50 85"
        stroke="currentColor"
        strokeWidth="6"
        strokeLinecap="round"
        className="text-secondary"
      />
      <line
        x1="50" y1="40" x2="50" y2="70"
        stroke="currentColor"
        strokeWidth="6"
        strokeLinecap="round"
        className="text-secondary"
      />
    </svg>
  );
};

export default Logo;
