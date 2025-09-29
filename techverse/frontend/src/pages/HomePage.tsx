import React from 'react'
import { motion } from 'framer-motion'
import { Link } from 'react-router-dom'

const HomePage: React.FC = () => {
  // Animation variants
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.2,
        delayChildren: 0.3
      }
    }
  }

  const itemVariants = {
    hidden: { opacity: 0, y: 50 },
    visible: {
      opacity: 1,
      y: 0,
      transition: {
        duration: 0.6,
        ease: "easeOut"
      }
    }
  }

  const stats = [
    { number: '5M+', label: 'مستخدم نشط' },
    { number: '1M+', label: 'مشروع مكتمل' },
    { number: '500K+', label: 'معاملة يومية' },
    { number: '100+', label: 'دولة مستخدمة' }
  ]

  const features = [
    {
      icon: '🎓',
      title: 'TechLearn',
      description: 'تعلم تفاعلي مع التقنيات المتقدمة بدورات معتمدة بـ AR/VR وذكاء اصطناعي',
      color: 'from-blue-500 to-teal-500',
      path: '/techlearn'
    },
    {
      icon: '🛒',
      title: 'TechMarket',
      description: 'سوق متكامل للمنتجات الرقمية، اشرِ، اشترِ، واستخدم المكونات القابلة لإعادة الاستخدام',
      color: 'from-purple-500 to-pink-500',
      path: '/techmarket'
    },
    {
      icon: '👥',
      title: 'TechHub',
      description: 'مجتمع احترافي يربط المطورين والخبراء في نظام بيئي تعاوني متكامل',
      color: 'from-green-500 to-emerald-500',
      path: '/techhub'
    },
    {
      icon: '💬',
      title: 'TechConnect',
      description: 'تواصل آمن مع دردشة جماعية/خاصة مشفرة ومكالمات فيديو بدقة 1080p',
      color: 'from-orange-500 to-red-500',
      path: '/techconnect'
    }
  ]

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <section className="relative min-h-screen flex items-center justify-center overflow-hidden bg-gradient-dark">
        {/* Animated Background */}
        <div className="absolute inset-0">
          <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,_var(--tw-gradient-stops))] from-techverse-dark/50 via-techverse-dark to-techverse-slate"></div>
          
          {/* Animated Particles */}
          {[...Array(50)].map((_, i) => (
            <motion.div
              key={i}
              className="absolute w-1 h-1 bg-techverse-sky rounded-full"
              initial={{
                x: Math.random() * window.innerWidth,
                y: Math.random() * window.innerHeight,
              }}
              animate={{
                y: [0, -30, 0],
                opacity: [0, 1, 0],
              }}
              transition={{
                duration: Math.random() * 3 + 2,
                repeat: Infinity,
                delay: Math.random() * 2,
              }}
            />
          ))}
        </div>

        {/* Hero Content */}
        <motion.div
          className="relative z-10 text-center text-white px-4 max-w-6xl mx-auto"
          variants={containerVariants}
          initial="hidden"
          animate="visible"
        >
          <motion.h1 
            className="text-5xl md:text-7xl font-display mb-6 leading-tight"
            variants={itemVariants}
          >
            <span className="block">مستقبل التقنية</span>
            <span className="block bg-gradient-to-r from-techverse-sky to-techverse-teal bg-clip-text text-transparent">
              في منصة واحدة
            </span>
          </motion.h1>

          <motion.p 
            className="text-xl md:text-2xl text-gray-300 mb-8 leading-relaxed max-w-3xl mx-auto"
            variants={itemVariants}
          >
            تعلم، ابتكر، واربح في النظام البيئي التقني الأكثر تطوراً. 
            تجمع TechVerse بين التعليم التفاعلي، السوق الرقمي، المجتمع الاحترافي، والتواصل الآمن.
          </motion.p>

          <motion.div 
            className="flex flex-col sm:flex-row gap-4 justify-center mb-12"
            variants={itemVariants}
          >
            <Link to="/techlearn">
              <motion.button 
                className="bg-gradient-tech text-white px-8 py-4 rounded-xl font-semibold text-lg hover:shadow-2xl transition-all duration-300 flex items-center space-x-2 space-x-reverse"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                <span>ابدأ رحلتك</span>
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 12h14m-7-7l7 7-7 7" />
                </svg>
              </motion.button>
            </Link>
            
            <motion.button 
              className="border-2 border-techverse-sky text-techverse-sky px-8 py-4 rounded-xl font-semibold text-lg hover:bg-techverse-sky hover:text-white transition-all duration-300 flex items-center space-x-2 space-x-reverse"
              whileHover={{ scale: 1.05 }}
              whileTap={{ scale: 0.95 }}
            >
              <span>شاهد العرض التوضيحي</span>
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <circle cx="12" cy="12" r="10" />
                <polygon points="10 8 16 12 10 16" />
              </svg>
            </motion.button>
          </motion.div>

          {/* Live Stats */}
          <motion.div 
            className="grid grid-cols-2 md:grid-cols-4 gap-6 max-w-2xl mx-auto"
            variants={itemVariants}
          >
            {stats.map((stat, index) => (
              <motion.div
                key={index}
                className="text-center p-4 bg-white/10 rounded-xl backdrop-blur-sm"
                whileHover={{ scale: 1.05 }}
                transition={{ type: "spring", stiffness: 300 }}
              >
                <div className="text-2xl md:text-3xl font-bold text-techverse-sky mb-1">
                  {stat.number}
                </div>
                <div className="text-sm text-gray-300">{stat.label}</div>
              </motion.div>
            ))}
          </motion.div>
        </motion.div>

        {/* Scroll Indicator */}
        <motion.div
          className="absolute bottom-8 left-1/2 transform -translate-x-1/2"
          animate={{ y: [0, 10, 0] }}
          transition={{ duration: 2, repeat: Infinity }}
        >
          <div className="w-6 h-10 border-2 border-techverse-sky rounded-full flex justify-center">
            <motion.div
              className="w-1 h-3 bg-techverse-sky rounded-full mt-2"
              animate={{ y: [0, 12, 0] }}
              transition={{ duration: 2, repeat: Infinity }}
            />
          </div>
        </motion.div>
      </section>

      {/* Features Section */}
      <section className="py-20 bg-gray-50">
        <div className="container mx-auto px-4">
          <motion.div
            initial={{ opacity: 0, y: 50 }}
            whileInView={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
            className="text-center mb-16"
          >
            <h2 className="text-4xl md:text-5xl font-display text-techverse-dark mb-4">
              النظام البيئي المتكامل
            </h2>
            <p className="text-xl text-gray-600 max-w-3xl mx-auto">
              اكتشف الميزات المتقدمة التي تجعل TechVerse المنصة التقنية الأكثر شمولية
            </p>
          </motion.div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-8">
            {features.map((feature, index) => (
              <motion.div
                key={index}
                initial={{ opacity: 0, y: 50 }}
                whileInView={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6, delay: index * 0.1 }}
                viewport={{ once: true }}
                whileHover={{ y: -10 }}
                className="group"
              >
                <Link to={feature.path}>
                  <div className="bg-white rounded-2xl p-6 shadow-lg hover:shadow-xl transition-all duration-300 h-full">
                    <div className={`w-16 h-16 rounded-2xl bg-gradient-to-r ${feature.color} flex items-center justify-center text-2xl mb-4 group-hover:scale-110 transition-transform duration-300`}>
                      {feature.icon}
                    </div>
                    <h3 className="text-xl font-semibold text-techverse-dark mb-3">
                      {feature.title}
                    </h3>
                    <p className="text-gray-600 leading-relaxed">
                      {feature.description}
                    </p>
                    <div className="mt-4 flex items-center text-techverse-sky font-medium">
                      <span>اكتشف المزيد</span>
                      <svg className="w-4 h-4 mr-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                        <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 12h14m-7-7l7 7-7 7" />
                      </svg>
                    </div>
                  </div>
                </Link>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-gradient-tech text-white">
        <div className="container mx-auto px-4 text-center">
          <motion.div
            initial={{ opacity: 0, scale: 0.9 }}
            whileInView={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.6 }}
            viewport={{ once: true }}
          >
            <h2 className="text-4xl md:text-5xl font-display mb-6">
              انضم إلى ثورة التقنية
            </h2>
            <p className="text-xl mb-8 max-w-2xl mx-auto">
              ابدأ رحلتك في عالم TechVerse اليوم وكن جزءاً من المجتمع التقني الأسرع نمواً
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <motion.button
                className="bg-white text-techverse-dark px-8 py-4 rounded-xl font-semibold text-lg hover:bg-gray-100 transition-all"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                انضم إلينا مجاناً
              </motion.button>
              <motion.button
                className="border-2 border-white text-white px-8 py-4 rounded-xl font-semibold text-lg hover:bg-white hover:text-techverse-dark transition-all"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                تواصل مع الفريق
              </motion.button>
            </div>
          </motion.div>
        </div>
      </section>
    </div>
  )
}

export default HomePage