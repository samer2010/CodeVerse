import React from 'react'
import { Link } from 'react-router-dom'

const Footer: React.FC = () => {
  const currentYear = new Date().getFullYear()

  const footerSections = [
    {
      title: 'TechVerse',
      links: [
        { name: 'عن TechVerse', path: '/about' },
        { name: 'فريق العمل', path: '/team' },
        { name: 'الوظائف', path: '/careers' },
        { name: 'الأخبار', path: '/news' },
      ],
    },
    {
      title: 'الخدمات',
      links: [
        { name: 'TechLearn', path: '/techlearn' },
        { name: 'TechMarket', path: '/techmarket' },
        { name: 'TechHub', path: '/techhub' },
        { name: 'TechConnect', path: '/techconnect' },
      ],
    },
    {
      title: 'الدعم',
      links: [
        { name: 'مركز المساعدة', path: '/help' },
        { name: 'الاتصال بنا', path: '/contact' },
        { name: 'الإبلاغ عن مشكلة', path: '/report' },
        { name: 'الشروط والأحكام', path: '/terms' },
      ],
    },
    {
      title: 'التواصل',
      links: [
        { name: '📧 info@techverse.com', path: 'mailto:info@techverse.com' },
        { name: '📞 +966 123 456 789', path: 'tel:+966123456789' },
        { name: '📍 الرياض، السعودية', path: '#' },
      ],
    },
  ]

  const socialLinks = [
    { name: 'Twitter', icon: '🐦', url: 'https://twitter.com/techverse' },
    { name: 'LinkedIn', icon: '💼', url: 'https://linkedin.com/company/techverse' },
    { name: 'GitHub', icon: '💻', url: 'https://github.com/techverse' },
    { name: 'Discord', icon: '🎮', url: 'https://discord.gg/techverse' },
  ]

  return (
    <footer className="bg-techverse-dark text-white">
      {/* Main Footer Content */}
      <div className="container mx-auto px-4 py-12">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-8">
          {/* Logo and Description */}
          <div className="lg:col-span-2">
            <div className="flex items-center space-x-2 space-x-reverse mb-4">
              <div className="w-12 h-12 bg-gradient-tech rounded-full flex items-center justify-center">
                <span className="text-white font-bold text-xl">TV</span>
              </div>
              <span className="text-2xl font-display tracking-wider">TechVerse</span>
            </div>
            <p className="text-gray-300 mb-6 leading-relaxed">
              TechVerse هو النظام البيئي التقني الموحد الذي يجمع التعليم التقني، السوق التجاري، 
              المجتمع الاحترافي، والتواصل الآمن في منصة واحدة متكاملة. نهدف إلى تمكين المطورين 
              والمهتمين بالتقنية من تحقيق إمكاناتهم الكاملة.
            </p>
            
            {/* Newsletter Subscription */}
            <div className="bg-techverse-slate/30 rounded-lg p-4">
              <h4 className="font-semibold mb-2">اشترك في النشرة البريدية</h4>
              <div className="flex space-x-2 space-x-reverse">
                <input 
                  type="email" 
                  placeholder="بريدك الإلكتروني"
                  className="flex-1 bg-white/10 border border-gray-600 rounded-lg px-3 py-2 text-white placeholder-gray-400 focus:outline-none focus:border-techverse-sky"
                />
                <button className="bg-gradient-tech text-white px-4 py-2 rounded-lg font-medium hover:shadow-lg transition-all">
                  اشتراك
                </button>
              </div>
            </div>
          </div>

          {/* Footer Links */}
          {footerSections.map((section, index) => (
            <div key={index}>
              <h4 className="font-semibold text-lg mb-4">{section.title}</h4>
              <ul className="space-y-2">
                {section.links.map((link, linkIndex) => (
                  <li key={linkIndex}>
                    <Link 
                      to={link.path}
                      className="text-gray-300 hover:text-techverse-sky transition-colors block py-1"
                    >
                      {link.name}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      </div>

      {/* Social Links and Copyright */}
      <div className="border-t border-techverse-slate/30">
        <div className="container mx-auto px-4 py-6">
          <div className="flex flex-col md:flex-row justify-between items-center space-y-4 md:space-y-0">
            {/* Social Links */}
            <div className="flex items-center space-x-4 space-x-reverse">
              {socialLinks.map((social, index) => (
                <a
                  key={index}
                  href={social.url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="w-10 h-10 bg-techverse-slate/30 rounded-full flex items-center justify-center hover:bg-techverse-sky transition-colors"
                  aria-label={social.name}
                >
                  <span className="text-lg">{social.icon}</span>
                </a>
              ))}
            </div>

            {/* Copyright */}
            <div className="text-gray-300 text-sm">
              <p>© {currentYear} TechVerse. جميع الحقوق محفوظة.</p>
            </div>

            {/* Additional Links */}
            <div className="flex items-center space-x-6 space-x-reverse text-sm text-gray-300">
              <Link to="/privacy" className="hover:text-white transition-colors">
                الخصوصية
              </Link>
              <Link to="/cookies" className="hover:text-white transition-colors">
                الكوكيز
              </Link>
              <Link to="/sitemap" className="hover:text-white transition-colors">
                خريطة الموقع
              </Link>
            </div>
          </div>
        </div>
      </div>

      {/* TechVerse Status Bar */}
      <div className="bg-techverse-sky/10 py-2">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-between text-xs text-gray-300">
            <div className="flex items-center space-x-4 space-x-reverse">
              <span>🛡️ مشفر بـ AES-256</span>
              <span>⚡ وقت استجابة أقل من 200ms</span>
              <span>🌍 متاح بـ 10 لغات</span>
            </div>
            <div className="flex items-center space-x-2 space-x-reverse">
              <div className="w-2 h-2 bg-green-400 rounded-full animate-pulse"></div>
              <span>النظام يعمل بكفاءة</span>
            </div>
          </div>
        </div>
      </div>
    </footer>
  )
}

export default Footer