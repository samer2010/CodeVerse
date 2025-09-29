import React from 'react'
import { Users, Target, Clock, TrendingUp } from 'lucide-react'

interface CrowdfundingSectionProps {
  crowdfundingData: any
  loading: boolean
}

const CrowdfundingSection: React.FC<CrowdfundingSectionProps> = ({ crowdfundingData, loading }) => {
  if (loading) {
    return (
      <div className="p-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="h-80 bg-gray-200 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  const campaigns = [
    {
      id: 1,
      title: 'منصة الذكاء الاصطناعي للتعليم',
      description: 'منصة تعليمية تستخدم الذكاء الاصطناعي لتخصيص تجربة التعلم',
      category: 'التعليم',
      goal: 50000,
      raised: 35000,
      backers: 245,
      daysLeft: 15,
      image: '/images/ai-education.jpg',
      status: 'نشط'
    },
    {
      id: 2,
      title: 'تطبيق الصحة الرقمية',
      description: 'تطبيق متكامل لإدارة الصحة واللياقة البدنية',
      category: 'الصحة',
      goal: 75000,
      raised: 45000,
      backers: 189,
      daysLeft: 30,
      image: '/images/health-app.jpg',
      status: 'نشط'
    },
    {
      id: 3,
      title: 'منصة التجارة الإلكترونية',
      description: 'منصة متكاملة للتجارة الإلكترونية للشركات الصغيرة',
      category: 'التجارة',
      goal: 30000,
      raised: 20000,
      backers: 156,
      daysLeft: 10,
      image: '/images/ecommerce.jpg',
      status: 'نشط'
    }
  ]

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">التمويل الجماعي</h2>
      
      {/* Campaigns Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 mb-8">
        {campaigns.map((campaign) => (
          <div key={campaign.id} className="bg-white border border-gray-200 rounded-lg shadow-sm hover:shadow-md transition-shadow">
            <div className="h-40 bg-gradient-to-r from-blue-500 to-purple-600 rounded-t-lg"></div>
            
            <div className="p-4">
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-medium text-blue-600 bg-blue-100 px-2 py-1 rounded-full">
                  {campaign.category}
                </span>
                <span className={`text-xs font-medium px-2 py-1 rounded-full ${
                  campaign.status === 'نشط' ? 'bg-green-100 text-green-800' : 'bg-gray-100 text-gray-800'
                }`}>
                  {campaign.status}
                </span>
              </div>
              
              <h3 className="font-semibold text-gray-900 mb-2">{campaign.title}</h3>
              <p className="text-sm text-gray-600 mb-4 line-clamp-2">{campaign.description}</p>
              
              {/* Progress Bar */}
              <div className="mb-4">
                <div className="flex justify-between text-sm mb-1">
                  <span>تم جمع ${campaign.raised.toLocaleString()}</span>
                  <span>${campaign.goal.toLocaleString()}</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-green-500 h-2 rounded-full" 
                    style={{ width: `${(campaign.raised / campaign.goal) * 100}%` }}
                  ></div>
                </div>
              </div>
              
              {/* Campaign Stats */}
              <div className="grid grid-cols-3 gap-4 text-center mb-4">
                <div>
                  <div className="flex items-center justify-center text-gray-500 mb-1">
                    <Target className="h-4 w-4 ml-1" />
                  </div>
                  <p className="text-sm font-medium">{Math.round((campaign.raised / campaign.goal) * 100)}%</p>
                </div>
                <div>
                  <div className="flex items-center justify-center text-gray-500 mb-1">
                    <Users className="h-4 w-4 ml-1" />
                  </div>
                  <p className="text-sm font-medium">{campaign.backers}</p>
                </div>
                <div>
                  <div className="flex items-center justify-center text-gray-500 mb-1">
                    <Clock className="h-4 w-4 ml-1" />
                  </div>
                  <p className="text-sm font-medium">{campaign.daysLeft} يوم</p>
                </div>
              </div>
              
              <button className="w-full bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition-colors">
                دعم المشروع
              </button>
            </div>
          </div>
        ))}
      </div>

      {/* Create Campaign Section */}
      <div className="bg-gradient-to-r from-purple-500 to-pink-600 rounded-lg p-6 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-xl font-bold mb-2">هل لديك فكرة مبتكرة؟</h3>
            <p className="text-purple-100 mb-4">
              ابدأ حملة تمويل جماعي واحصل على الدعم من مجتمع TechVerse
            </p>
            <button className="bg-white text-purple-600 font-medium py-2 px-6 rounded-lg hover:bg-gray-100 transition-colors">
              إنشاء حملة جديدة
            </button>
          </div>
          <TrendingUp className="h-16 w-16 opacity-80" />
        </div>
      </div>

      {/* My Campaigns */}
      <div className="mt-8">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">حملاتي</h3>
        <div className="bg-white border border-gray-200 rounded-lg shadow-sm">
          <div className="px-6 py-4 border-b border-gray-200">
            <h4 className="font-medium text-gray-900">حملاتي النشطة</h4>
          </div>
          
          <div className="p-6 text-center">
            <TrendingUp className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            <p className="text-gray-600 mb-4">لا توجد حملات نشطة حالياً</p>
            <button className="bg-blue-600 text-white py-2 px-4 rounded-md hover:bg-blue-700 transition-colors">
              إنشاء أول حملة
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

export default CrowdfundingSection