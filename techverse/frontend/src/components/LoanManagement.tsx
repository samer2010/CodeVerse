import React from 'react'
import { Calendar, Clock, CheckCircle, XCircle } from 'lucide-react'

interface LoanManagementProps {
  loanData: any
  loading: boolean
}

const LoanManagement: React.FC<LoanManagementProps> = ({ loanData, loading }) => {
  if (loading) {
    return (
      <div className="p-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="space-y-4">
            {[...Array(3)].map((_, i) => (
              <div key={i} className="h-24 bg-gray-200 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  const loans = [
    {
      id: 1,
      amount: 5000,
      interestRate: 5,
      duration: 12,
      monthlyPayment: 438.71,
      remainingBalance: 3500,
      nextPaymentDate: '2024-04-15',
      status: 'نشط',
      totalPaid: 1500
    },
    {
      id: 2,
      amount: 10000,
      interestRate: 7,
      duration: 24,
      monthlyPayment: 467.87,
      remainingBalance: 8000,
      nextPaymentDate: '2024-04-20',
      status: 'نشط',
      totalPaid: 2000
    },
    {
      id: 3,
      amount: 3000,
      interestRate: 4,
      duration: 6,
      monthlyPayment: 517.50,
      remainingBalance: 0,
      nextPaymentDate: '2024-03-01',
      status: 'مسدد',
      totalPaid: 3000
    }
  ]

  const activeLoans = loans.filter(loan => loan.status === 'نشط')
  const totalActiveBalance = activeLoans.reduce((sum, loan) => sum + loan.remainingBalance, 0)
  const totalMonthlyPayments = activeLoans.reduce((sum, loan) => sum + loan.monthlyPayment, 0)

  return (
    <div className="p-6">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">إدارة القروض</h2>
      
      {/* Loan Summary */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
        <div className="bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-100">إجمالي القروض النشطة</p>
              <p className="text-2xl font-bold">${totalActiveBalance.toLocaleString()}</p>
            </div>
            <Calendar className="h-8 w-8" />
          </div>
        </div>
        
        <div className="bg-gradient-to-r from-green-500 to-emerald-600 rounded-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-green-100">الدفعات الشهرية</p>
              <p className="text-2xl font-bold">${totalMonthlyPayments.toLocaleString()}</p>
            </div>
            <Clock className="h-8 w-8" />
          </div>
        </div>
        
        <div className="bg-gradient-to-r from-orange-500 to-red-600 rounded-lg p-6 text-white">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-orange-100">القروض المسددة</p>
              <p className="text-2xl font-bold">{loans.filter(l => l.status === 'مسدد').length}</p>
            </div>
            <CheckCircle className="h-8 w-8" />
          </div>
        </div>
      </div>

      {/* Active Loans */}
      <div className="bg-white border border-gray-200 rounded-lg shadow-sm mb-8">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">القروض النشطة</h3>
        </div>
        
        <div className="divide-y divide-gray-200">
          {activeLoans.map((loan) => (
            <div key={loan.id} className="px-6 py-4">
              <div className="flex items-center justify-between">
                <div className="flex-1">
                  <h4 className="text-lg font-medium text-gray-900">القرض #{loan.id}</h4>
                  <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-2">
                    <div>
                      <p className="text-sm text-gray-500">المبلغ الأصلي</p>
                      <p className="font-medium">${loan.amount.toLocaleString()}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">سعر الفائدة</p>
                      <p className="font-medium">{loan.interestRate}%</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">الدفعة الشهرية</p>
                      <p className="font-medium">${loan.monthlyPayment.toLocaleString()}</p>
                    </div>
                    <div>
                      <p className="text-sm text-gray-500">المتبقي</p>
                      <p className="font-medium">${loan.remainingBalance.toLocaleString()}</p>
                    </div>
                  </div>
                </div>
                
                <div className="text-right">
                  <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800">
                    {loan.status}
                  </span>
                  <p className="text-sm text-gray-500 mt-1">
                    الدفعة القادمة: {loan.nextPaymentDate}
                  </p>
                  <button className="bg-blue-600 text-white text-sm py-1 px-3 mt-2 rounded-md hover:bg-blue-700 transition-colors">
                    سدد الآن
                  </button>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Loan Application */}
      <div className="bg-white border border-gray-200 rounded-lg shadow-sm">
        <div className="px-6 py-4 border-b border-gray-200">
          <h3 className="text-lg font-semibold text-gray-900">طلب قرض جديد</h3>
        </div>
        
        <div className="p-6">
          <form className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  مبلغ القرض
                </label>
                <input
                  type="number"
                  className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="أدخل المبلغ"
                  min="100"
                  max="100000"
                />
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  المدة (شهر)
                </label>
                <select className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                  <option value="">اختر المدة</option>
                  <option value="6">6 أشهر</option>
                  <option value="12">12 شهر</option>
                  <option value="24">24 شهر</option>
                  <option value="36">36 شهر</option>
                </select>
              </div>
              
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  الغرض
                </label>
                <select className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500">
                  <option value="">اختر الغرض</option>
                  <option value="business">تطوير الأعمال</option>
                  <option value="education">التعليم</option>
                  <option value="personal">شخصي</option>
                  <option value="investment">استثماري</option>
                </select>
              </div>
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                الوصف
              </label>
              <textarea
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                rows={3}
                placeholder="صف الغرض من القرض"
              ></textarea>
            </div>
            
            <div className="flex justify-end">
              <button type="submit" className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors">
                تقديم طلب القرض
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}

export default LoanManagement