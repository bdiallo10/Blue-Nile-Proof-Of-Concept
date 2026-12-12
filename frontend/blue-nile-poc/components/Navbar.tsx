
"use client";

import Link from "next/link";
import { useState } from "react";

const navLinks = [
  { name: "Engagement Rings", href: "#categories" },
  { name: "Diamonds", href: "#categories" },
  { name: "Wedding Rings", href: "#categories" },
  { name: "Fine Jewelry", href: "#products" },
  { name: "Gifts", href: "#products" },
];

export default function Navbar() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [searchOpen, setSearchOpen] = useState(false);

  return (
    <header className="w-full bg-white border-b border-gray-200">

      {/* Announcement Bar */}
      <div className="bg-[#102c46] text-white text-center px-4 py-2 text-xs">
        Disclaimer: This is not Blue Nile official website. This is a class project to provide a proof of concept
      </div>

      {/* Main Navbar */}
      <div className="flex items-center justify-between px-4 md:px-12 py-4">

        {/* Mobile Hamburger Menu */}
        <button
          type="button"
          className="md:hidden text-[#102c46] text-2xl"
          onClick={() => setMenuOpen(!menuOpen)}
          aria-label="Toggle navigation menu"
          aria-expanded={menuOpen}
          aria-controls="mobile-navigation"
        >
          {menuOpen ? "✕" : "☰"}
        </button>

        {/* Logo */}
        <Link
          href="/"
          className="font-serif text-xl sm:text-2xl md:text-3xl tracking-widest text-[#102c46]"
        >
          BLUE NILE Proof of Concept
        </Link>

        {/* Desktop Search and Account */}
        <div className="hidden md:flex items-center gap-6">
          <input
            type="search"
            placeholder="Search jewelry..."
            aria-label="Search jewelry"
            className="border border-gray-300 rounded px-4 py-2 text-sm"
          />

          <span className="text-sm text-[#102c46]">
            Account
          </span>

          <span className="text-sm text-[#102c46]">
            Cart
          </span>
        </div>

        {/* Mobile Search Button */}
        <button
          type="button"
          className="md:hidden text-xl text-[#102c46]"
          onClick={() => setSearchOpen(!searchOpen)}
          aria-label="Toggle search"
          aria-expanded={searchOpen}
        >
          ⌕
        </button>
      </div>

      {/* Mobile Search */}
      {searchOpen && (
        <div className="md:hidden px-4 pb-4">
          <input
            type="search"
            placeholder="Search jewelry..."
            aria-label="Search jewelry"
            className="w-full border border-gray-300 rounded px-4 py-2"
          />
        </div>
      )}

      {/* Desktop Navigation */}
      <nav className="hidden md:flex justify-center flex-wrap gap-8 px-4 py-4 text-sm font-medium text-[#102c46] border-t border-gray-100">
        {navLinks.map((link) => (
          <Link
            key={link.name}
            href={link.href}
            className="hover:text-blue-500 transition"
          >
            {link.name}
          </Link>
        ))}
      </nav>

      {/* Mobile Navigation */}
      {menuOpen && (
        <nav
          id="mobile-navigation"
          className="md:hidden bg-white border-t border-gray-200 px-6 py-4"
        >
          <div className="flex flex-col gap-5">
            {navLinks.map((link) => (
              <Link
                key={link.name}
                href={link.href}
                onClick={() => setMenuOpen(false)}
                className="text-[#102c46] text-sm font-medium border-b border-gray-100 pb-3"
              >
                {link.name}
              </Link>
            ))}
          </div>
        </nav>
      )}
    </header>
  );
}
