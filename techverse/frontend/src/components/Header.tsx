import React, { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { motion, AnimatePresence } from 'framer-motion'

const Header: React.FC = () => {
  const [isMenuOpen, setIsMenuOpen] = useState(false)
  const location = useLocation()

  const navigationItems = [
    { name: 'الرئيسية', path: '/', icon: '🏠' },
    { name: 'TechLearn', path: '/techlearn', icon: '🎓' },
    { name: 'TechMarket', path: '/techmarket', icon: '🛒' },
    { name: 'TechHub', path: '/techhub', icon: '👥' },
    { name: 'TechConnect', path: '/techconnect', icon: '💬' },
  ]

  const isActivePath = (path: string) => {
    return location.pathname === path
  }

  return (
    <header className="bg-techverse-dark text-white shadow-lg sticky top-0 z-40">
      <div className="container mx-auto px-4">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <Link to="/" className="flex items-center space-x-2 space-x-reverse">
            <div className="w-10 h-10 bg-gradient-tech rounded-full flex items-center justify-center">
              <span className="text-white font-bold text-lg">TV</span>
            </div>
            <span className="text-xl font-display tracking-wider">TechVerse</span>
          </Link>

          {/* Desktop Navigation */}
          <nav className="hidden md:flex items-center space-x-6 space-x-reverse">
            {navigationItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center space-x-1 space-x-reverse px-3 py-2 rounded-lg transition-all duration-200 ${
                  isActivePath(item.path)
                    ? 'bg-techverse-sky text-white shadow-lg'
                    : 'text-gray-300 hover:text-white hover:bg-techverse-slate/50'
                }`}
              >
                <span>{item.icon}</span>
                <span className="font-medium">{item.name}</span>
              </Link>
            ))}
          </nav>

          {/* Auth Buttons - Desktop */}
          <div className="hidden md:flex items-center space-x-4 space-x-reverse">
            <button className="text-gray-300 hover:text-white transition-colors">
              تسجيل الدخول
            </button>
            <button className="bg-gradient-tech text-white px-6 py-2 rounded-lg font-medium hover:shadow-lg transition-all">
              انضم إلينا
            </button>
          </div>

          {/* Mobile Menu Button */}
          <button
            className="md:hidden p-2 rounded-lg text-gray-300 hover:text-white hover:bg-techverse-slate/50"
            onClick={() => setIsMenuOpen(!isMenuOpen)}
            aria-label="فتح القائمة"
          >
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>
        </div>

        {/* Mobile Navigation */}
        <AnimatePresence>
          {isMenuOpen && (
            <motion.div
              initial={{ opacity: 0, height: 0 }}
              animate={{ opacity: 1, height: 'auto' }}
              exit={{ opacity: 0, height: 0 }}
              transition={{ duration: 0.3 }}
              className="md:hidden overflow-hidden"
            >
              <div className="py-4 border-t border-techverse-slate/30">
                {navigationItems.map((item) => (
                  <Link
                    key={item.path}
                    to={item.path}
                    className={`flex items-center space-x-3 space-x-reverse px-4 py-3 rounded-lg transition-all duration-200 ${
                      isActivePath(item.path)
                        ? 'bg-techverse-sky text-white'
                        : 'text-gray-300 hover:text-white hover:bg-techverse-slate/30'
                    }`}
                    onClick={() => setIsMenuOpen(false)}
                  >
                    <span className="text-lg">{item.icon}</span>
                    <span className="font-medium">{item.name}</span>
                  </Link>
                ))}
                
                {/* Mobile Auth Buttons */}
                <div className="flex flex-col space-y-3 mt-4 px-4">
                  <button className="text-gray-300 hover:text-white text-right py-2">
                    تسجيل الدخول
                  </button>
                  <button className="bg-gradient-tech text-white py-3 rounded-lg font-medium">
                    انضم إلينا
                  </button>
                </div>
              </div>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* TechVerse Status Bar */}
      <div className="bg-techverse-sky/20 py-1">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-center space-x-6 space-x-reverse text-xs">
            <div className="flex items-center space-x-1 space-x-reverse">
              <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
              <span>النظام يعمل بكفاءة</span>
            </div>
            <div className="flex items-center space-x-1 space-x-reverse">
              <span>👥 5M+ مستخدم نشط</span>
            </div>
            <div className="flex items-center space-x-1 space-x-reverse">
              <span>🚀 99.9% وقت تشغيل</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  )
}

export default Header