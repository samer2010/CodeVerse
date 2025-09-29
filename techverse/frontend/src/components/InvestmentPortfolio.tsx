import React from 'react'
import { TrendingUp, TrendingDown, PieChart, DollarSign } from 'lucide-react'

interface InvestmentPortfolioProps {
  portfolioData: any
  loading: boolean
}

const InvestmentPortfolio: React.FC<InvestmentPortfolioProps> = ({ portfolioData, loading }) => {
  if (loading) {
    return (
      <div className="p-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="h-64 bg-gray-200 rounded"></div>
            <div className="h-64 bg-gray-200 rounded"></div>
          </div>
        </div>
      </div>
    )
  }

  const investments = [
    {
      name: 'مشروع الذكاء الاصطناعي',
      type: 'تمويل جماعي',
      amount: 5000,
      currentValue: 7500,
      roi: 50,
      status: 'نشط',
      startDate: '2024-01-15',
      endDate: '2024-12-15'
    },
    {
      name: 'منصة التعليم الرقمي',
      type: 'استثمار مباشر',
      amount: 10000,
      currentValue: 12000,
      roi: 20,
      status: 'نشط',
      startDate: '2024-02-01',
      endDate: '2025-02-01'
    },
    {
      name: 'تطبيق الجوال',
      type: 'تمويل جماعي',
      amount: 3000,
      currentValue: 4500,
      roi: 50,
      status: 'مكتمل',
      startDate: '2023-11-01',
      endDate: '2024-05-01'
    }
  ]

  const totalInvested = investments.reduce((sum, inv) => sum + inv.amount, 0)
  const totalCurrentValue = investments.reduce((sum, inv) => sum + inv.currentValue, 0)
  const totalROI = ((totalCurrentValue - totalInvested) / totalInvested) * 100

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">محفظة الاستثمارات</h2>
      
      {/* Portfolio Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-gradient-to-r from-green-500 to-emerald-600 rounded-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-green-100">إجمالي الاستثمار</p>
              <p className="text-2xl font-bold">${totalInvested.toLocaleString()}</p>
            </div>
            <DollarSign className="h-8 w-8" />
          </div>
        </div>
        
        <div className="bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-100">القيمة الحالية</p>
              <p className="text-2xl font-bold">${totalCurrentValue.toLocaleString()}</p>
            </div>
            <PieChart className="h-8 w-8" />
          </div>
        </div>
        
        <div className={`rounded-lg p-6 text-white ${
          totalROI >= 0 
            ? 'bg-gradient-to-r from-green-500 to-emerald-600' 
            : 'bg-gradient-to-r from-red-500 to-pink-600'
        }`}>
          <div className="flex items-center justify-between">
            <div>
              <p className="text-opacity-90">العائد على الاستثمار</p>
              <p className="text-2xl font-bold">{totalROI.toFixed(1)}%</p>
            </div>
            {totalROI >= 0 ? (
              <TrendingUp className="h-8 w-8" />
            ) : (
              <TrendingDown className="h-8 w-8" />
            )}
          </div>
        </div>
      </div>

      {/* Investments List */}
      <div className="bg-white border border-gray-200 rounded-lg shadow-sm">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">الاستثمارات النشطة</h3>
        </div>
        
        <div className="divide-y divide-gray-200">
          {investments.map((investment, index) => (
            <div key={index} className="px-6 py-4">
              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <h4 className="text-lg font-medium text-gray-900">{investment.name}</h4>
                  <p className="text-sm text-gray-500">{investment.type}</p>
                  <div className="flex items-center mt-2 space-x-4 space-x-reverse">
                    <span className="text-sm text-gray-600">
                      المبلغ: ${investment.amount.toLocaleString()}
                    </span>
                    <span className="text-sm text-gray-600">
                      القيمة الحالية: ${investment.currentValue.toLocaleString()}
                    </span>
                    <span className={`text-sm font-medium ${
                      investment.roi >= 0 ? 'text-green-600' : 'text-red-600'
                    }`}>
                      العائد: {investment.roi}%
                    </span>
                  </div>
                </div>
                
                <div className="text-right">
                  <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${
                    investment.status === 'نشط' 
                      ? 'bg-green-100 text-green-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}>
                    {investment.status}
                  </span>
                  <p className="text-sm text-gray-500 mt-1">
                    {investment.startDate} - {investment.endDate}
                  </p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Investment Opportunities */}
      <div className="mt-8">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">فرص استثمارية جديدة</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[
            {
              name: 'منصة التجارة الإلكترونية',
              category: 'التجارة الإلكترونية',
              target: 50000,
              raised: 35000,
              daysLeft: 15,
              risk: 'متوسط'
            },
            {
              name: 'تطبيق الصحة الرقمية',
              category: 'التكنولوجيا الصحية',
              target: 75000,
              raised: 45000,
              daysLeft: 30,
              risk: 'منخفض'
            },
            {
              name: 'منصة التعليم عن بعد',
              category: 'التعليم',
              target: 30000,
              raised: 20000,
              daysLeft: 10,
              risk: 'منخفض'
            }
          ].map((opportunity, index) => (
            <div key={index} className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm">
              <h4 className="font-medium text-gray-900 mb-2">{opportunity.name}</h4>
              <p className="text-sm text-gray-500 mb-3">{opportunity.category}</p>
              
              <div className="mb-3">
                <div className="flex justify-between text-sm mb-1">
                  <span>التقدم</span>
                  <span>{Math.round((opportunity.raised / opportunity.target) * 100)}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div 
                    className="bg-green-500 h-2 rounded-full" 
                    style={{ width: `${(opportunity.raised / opportunity.target) * 100}%` }}
                  ></div>
                </div>
              </div>
              
              <div className="flex justify-between text-sm text-gray-600 mb-3">
                <span>المبلغ المستهدف: ${opportunity.target.toLocaleString()}</span>
                <span>الأيام المتبقية: {opportunity.daysLeft}</span>
              </div>
              
              <div className="flex justify-between items-center">
                <span className={`text-xs px-2 py-1 rounded-full ${
                  opportunity.risk === 'منخفض' ? 'bg-green-100 text-green-800' :
                  opportunity.risk === 'متوسط' ? 'bg-yellow-100 text-yellow-800' :
                  'bg-red-100 text-red-800'
                }`}>
                  المخاطرة: {opportunity.risk}
                </span>
                <button className="bg-blue-600 text-white text-sm py-1 px-3 rounded-md hover:bg-blue-700 transition-colors">
                  استثمر الآن
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

export default InvestmentPortfolio