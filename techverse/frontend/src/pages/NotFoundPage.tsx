import React from 'react'
import { Link } from 'react-router-dom'
import { motion } from 'framer-motion'

const NotFoundPage: React.FC = () => {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-dark text-white">
      <div className="text-center px-4">
        <motion.div
          initial={{ opacity: 0, y: 50 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6 }}
        >
          {/* 404 Animation */}
          <motion.div
            className="text-9xl font-display mb-4"
            animate={{ 
              scale: [1, 1.1, 1],
              rotate: [0, 5, -5, 0]
            }}
            transition={{ 
              duration: 2,
              repeat: Infinity,
              repeatType: "reverse"
            }}
          >
            404
          </motion.div>
          
          <h1 className="text-4xl md:text-5xl font-bold mb-4">
            الصفحة غير موجودة
          </h1>
          
          <p className="text-xl text-gray-300 mb-8 max-w-md mx-auto">
            عذراً، الصفحة التي تبحث عنها غير موجودة. قد تكون تم نقلها أو حذفها.
          </p>
          
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link to="/">
              <motion.button
                className="bg-techverse-sky text-white px-6 py-3 rounded-lg font-medium hover:bg-techverse-teal transition-colors"
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
              >
                العودة إلى الرئيسية
              </motion.button>
            </Link>
            
            <button
              onClick={() => window.history.back()}
              className="border border-gray-600 text-gray-300 px-6 py-3 rounded-lg font-medium hover:border-gray-400 hover:text-white transition-colors"
            >
              الرجوع للخلف
            </button>
          </div>
        </motion.div>
      </div>
    </div>
  )
}

export default NotFoundPage