import React from 'react'
import { TrendingUp, DollarSign, Users, Target } from 'lucide-react'

interface FinancialAnalyticsProps {
  analyticsData: any
  loading: boolean
}

const FinancialAnalytics: React.FC<FinancialAnalyticsProps> = ({ analyticsData, loading }) => {
  if (loading) {
    return (
      <div className="p-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="h-80 bg-gray-200 rounded"></div>
            <div className="h-80 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    )
  }

  const monthlyData = [
    { month: 'يناير', income: 5000, expenses: 3000, investments: 2000 },
    { month: 'فبراير', income: 6000, expenses: 3500, investments: 2500 },
    { month: 'مارس', income: 7000, expenses: 4000, investments: 3000 },
    { month: 'أبريل', income: 8000, expenses: 4500, investments: 3500 },
    { month: 'مايو', income: 9000, expenses: 5000, investments: 4000 },
    { month: 'يونيو', income: 10000, expenses: 5500, investments: 4500 }
  ]

  const portfolioAllocation = [
    { category: 'الأسهم', value: 40, color: '#3B82F6' },
    { category: 'السندات', value: 25, color: '#10B981' },
    { category: 'العقارات', value: 20, color: '#F59E0B' },
    { category: 'العملات المشفرة', value: 15, color: '#8B5CF6' }
  ]

  const performanceMetrics = [
    { metric: 'إجمالي الدخل', value: '$54,000', change: '+15%', positive: true },
    { metric: 'إجمالي المصروفات', value: '$25,500', change: '+8%', positive: false },
    { metric: 'صافي الربح', value: '$28,500', change: '+22%', positive: true },
    { metric: 'العائد على الاستثمار', value: '18.5%', change: '+3.2%', positive: true }
  ]

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">التحليلات المالية</h2>
      
      {/* Performance Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {performanceMetrics.map((metric, index) => (
          <div key={index} className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600">{metric.metric}</p>
                <p className="text-2xl font-bold text-gray-900">{metric.value}</p>
              </div>
              <div className={`flex items-center ${
                metric.positive ? 'text-green-600' : 'text-red-600'
              }`}>
                <TrendingUp className={`h-4 w-4 ml-1 ${
                  !metric.positive ? 'transform rotate-180' : ''
                }`} />
                <span className="text-sm font-medium">{metric.change}</span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Charts Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        {/* Monthly Income vs Expenses */}
        <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">الدخل مقابل المصروفات</h3>
          <div className="h-64">
            {/* Simple bar chart representation */}
            <div className="flex items-end justify-between h-48 space-x-2 space-x-reverse">
              {monthlyData.map((data, index) => (
                <div key={index} className="flex flex-col items-center flex-1">
                  <div className="flex items-end space-x-1 space-x-reverse w-full">
                    <div 
                      className="bg-blue-500 rounded-t w-full"
                      style={{ height: `${(data.income / 10000) * 100}%` }}
                    ></div>
                    <div 
                      className="bg-red-500 rounded-t w-full"
                      style={{ height: `${(data.expenses / 10000) * 100}%` }}
                    ></div>
                  </div>
                  <span className="text-xs text-gray-600 mt-2">{data.month}</span>
                </div>
              ))}
            </div>
            <div className="flex justify-center space-x-4 space-x-reverse mt-4">
              <div className="flex items-center">
                <div className="w-3 h-3 bg-blue-500 rounded mr-2"></div>
                <span className="text-sm text-gray-600">الدخل</span>
              </div>
              <div className="flex items-center">
                <div className="w-3 h-3 bg-red-500 rounded mr-2"></div>
                <span className="text-sm text-gray-600">المصروفات</span>
              </div>
            </div>
          </div>
        </div>

        {/* Portfolio Allocation */}
        <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">توزيع المحفظة</h3>
          <div className="flex items-center justify-center h-64">
            <div className="relative w-48 h-48">
              {/* Simple pie chart representation */}
              <div className="absolute inset-0 rounded-full border-8"
                style={{
                  background: `conic-gradient(
                    #3B82F6 0% 40%,
                    #10B981 40% 65%,
                    #F59E0B 65% 85%,
                    #8B5CF6 85% 100%
                  )`
                }}
              ></div>
              <div className="absolute inset-8 bg-white rounded-full"></div>
              <div className="absolute inset-0 flex items-center justify-center">
                <div className="text-center">
                  <DollarSign className="h-8 w-8 text-gray-400 mx-auto mb-1" />
                  <span className="text-sm text-gray-600">المحفظة</span>
                </div>
              </div>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-2 mt-4">
            {portfolioAllocation.map((item, index) => (
              <div key={index} className="flex items-center">
                <div 
                  className="w-3 h-3 rounded mr-2"
                  style={{ backgroundColor: item.color }}
                ></div>
                <span className="text-sm text-gray-600 flex-1">{item.category}</span>
                <span className="text-sm font-medium">{item.value}%</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Financial Goals */}
      <div className="bg-white border border-gray-200 rounded-lg shadow-sm mb-8">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">الأهداف المالية</h3>
        </div>
        
        <div className="p-6">
          <div className="space-y-6">
            {[
              { goal: 'توفير للتقاعد', target: 100000, current: 45000, deadline: '2035' },
              { goal: 'شراء منزل', target: 200000, current: 75000, deadline: '2026' },
              { goal: 'تعليم الأبناء', target: 50000, current: 15000, deadline: '2028' }
            ].map((goal, index) => (
              <div key={index}>
                <div className="flex justify-between items-center mb-2">
                  <span className="font-medium text-gray-900">{goal.goal}</span>
                  <span className="text-sm text-gray-600">الموعد النهائي: {goal.deadline}</span>
                </div>
                <div className="flex items-center space-x-4 space-x-reverse">
                  <div className="flex-1">
                    <div className="w-full bg-gray-200 rounded-full h-2">
                      <div 
                        className="bg-green-500 h-2 rounded-full"
                        style={{ width: `${(goal.current / goal.target) * 100}%` }}
                      ></div>
                    </div>
                  </div>
                  <div className="text-right">
                    <span className="text-sm font-medium">
                      ${goal.current.toLocaleString()} / ${goal.target.toLocaleString()}
                    </span>
                    <span className="text-xs text-gray-600 block">
                      {Math.round((goal.current / goal.target) * 100)}%
                    </span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Recommendations */}
      <div className="bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg p-6 text-white">
        <div className="flex items-center justify-between">
          <div>
            <h3 className="text-xl font-bold mb-2">توصيات مالية</h3>
            <p className="text-blue-100 mb-4">
              بناءً على تحليل أدائك المالي، نوصي بما يلي:
            </p>
            <ul className="space-y-2 text-blue-100">
              <li>• زيادة الاستثمار في الأسهم بنسبة 10%</li>
              <li>• تقليل المصروفات غير الضرورية بنسبة 15%</li>
              <li>• تنويع المحفظة الاستثمارية</li>
              <li>• زيادة الادخار للتقاعد</li>
            </ul>
          </div>
          <Target className="h-16 w-16 opacity-80" />
        </div>
      </div>
    </div>
  )
}

export default FinancialAnalytics