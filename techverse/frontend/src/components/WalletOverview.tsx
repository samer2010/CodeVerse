import React from 'react'
import { Eye, EyeOff, Download, Upload, Lock, Unlock } from 'lucide-react'

interface WalletOverviewProps {
  walletData: any
  loading: boolean
}

const WalletOverview: React.FC<WalletOverviewProps> = ({ walletData, loading }) => {
  const [showBalances, setShowBalances] = React.useState(true)

  if (loading) {
    return (
      <div className="p-6">
        <div className="animate-pulse">
          <div className="h-8 bg-gray-200 rounded w-1/4 mb-4"></div>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            {[...Array(4)].map((_, i) => (
              <div key={i} className="h-32 bg-gray-200 rounded"></div>
            ))}
          </div>
        </div>
      </div>
    )
  }

  const balances = [
    {
      name: 'TechCoin',
      balance: walletData?.techcoin_balance || 0,
      value: (walletData?.techcoin_balance || 0) * 0.25, // Assuming 1 TechCoin = $0.25
      currency: 'TC',
      color: 'bg-blue-500'
    },
    {
      name: 'الدولار الأمريكي',
      balance: walletData?.usd_balance || 0,
      value: walletData?.usd_balance || 0,
      currency: 'USD',
      color: 'bg-green-500'
    },
    {
      name: 'Bitcoin',
      balance: walletData?.btc_balance || 0,
      value: (walletData?.btc_balance || 0) * 45000, // Assuming BTC price
      currency: 'BTC',
      color: 'bg-orange-500'
    },
    {
      name: 'Ethereum',
      balance: walletData?.eth_balance || 0,
      value: (walletData?.eth_balance || 0) * 3000, // Assuming ETH price
      currency: 'ETH',
      color: 'bg-purple-500'
    }
  ]

  const totalValue = balances.reduce((sum, balance) => sum + balance.value, 0)

  return (
    <div className="p-6">
      {/* Header */}
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold text-gray-900">نظرة عامة على المحفظة</h2>
        <div className="flex items-center space-x-4 space-x-reverse">
          <button
            onClick={() => setShowBalances(!showBalances)}
            className="flex items-center text-sm text-gray-600 hover:text-gray-900"
          >
            {showBalances ? <EyeOff className="h-4 w-4 ml-1" /> : <Eye className="h-4 w-4 ml-1" />}
            {showBalances ? 'إخفاء الأرصدة' : 'إظهار الأرصدة'}
          </button>
          {walletData?.is_locked ? (
            <span className="flex items-center text-red-600 text-sm">
              <Lock className="h-4 w-4 ml-1" />
              المحفظة مقفلة
            </span>
          ) : (
            <span className="flex items-center text-green-600 text-sm">
              <Unlock className="h-4 w-4 ml-1" />
              المحفظة نشطة
            </span>
          )}
        </div>
      </div>

      {/* Total Value */}
      <div className="bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg p-6 mb-6 text-white">
        <div className="flex justify-between items-center">
          <div>
            <p className="text-blue-100">القيمة الإجمالية</p>
            <p className="text-3xl font-bold">
              ${showBalances ? totalValue.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '•••••'}
            </p>
          </div>
          <div className="text-right">
            <p className="text-blue-100">الحد اليومي للسحب</p>
            <p className="text-xl font-semibold">
              ${walletData?.withdrawal_limit_24h?.toLocaleString('en-US') || '10,000'}
            </p>
          </div>
        </div>
      </div>

      {/* Balance Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-6">
        {balances.map((balance, index) => (
          <div key={index} className="bg-white border border-gray-200 rounded-lg p-4 shadow-sm">
            <div className="flex justify-between items-start mb-2">
              <span className={`${balance.color} w-3 h-3 rounded-full`}></span>
              <span className="text-sm text-gray-500">{balance.currency}</span>
            </div>
            <p className="text-lg font-semibold text-gray-900 mb-1">
              {showBalances ? balance.balance.toLocaleString('en-US', { maximumFractionDigits: 8 }) : '•••••'}
            </p>
            <p className="text-sm text-gray-600">
              ${showBalances ? balance.value.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }) : '•••••'}
            </p>
            <p className="text-xs text-gray-500 mt-2">{balance.name}</p>
          </div>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="bg-gray-50 rounded-lg p-4">
        <h3 className="font-semibold text-gray-900 mb-4">إجراءات سريعة</h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          <button className="flex items-center justify-center p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
            <Upload className="h-5 w-5 text-green-600 ml-2" />
            <span>إيداع</span>
          </button>
          <button className="flex items-center justify-center p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
            <Download className="h-5 w-5 text-red-600 ml-2" />
            <span>سحب</span>
          </button>
          <button className="flex items-center justify-center p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
            <svg className="h-5 w-5 text-blue-600 ml-2" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-11a1 1 0 10-2 0v2H7a1 1 0 100 2h2v2a1 1 0 102 0v-2h2a1 1 0 100-2h-2V7z" clipRule="evenodd" />
            </svg>
            <span>تحويل</span>
          </button>
          <button className="flex items-center justify-center p-3 bg-white border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors">
            <svg className="h-5 w-5 text-purple-600 ml-2" fill="currentColor" viewBox="0 0 20 20">
              <path d="M13 6a3 3 0 11-6 0 3 3 0 016 0zM18 8a2 2 0 11-4 0 2 2 0 014 0zM14 15a4 4 0 00-8 0v3h8v-3z" />
            </svg>
            <span>Staking</span>
          </button>
        </div>
      </div>

      {/* Staking Info */}
      {walletData?.staked_balance > 0 && (
        <div className="mt-6 bg-gradient-to-r from-green-500 to-emerald-600 rounded-lg p-6 text-white">
          <div className="flex justify-between items-center">
            <div>
              <p className="text-green-100">المبلغ المُستثمر في Staking</p>
              <p className="text-2xl font-bold">
                {showBalances ? walletData.staked_balance.toLocaleString('en-US', { maximumFractionDigits: 8 }) : '•••••'} TC
              </p>
              <p className="text-green-100 mt-1">مكافآت Staking</p>
              <p className="text-lg">
                +{showBalances ? walletData.staking_rewards.toLocaleString('en-US', { maximumFractionDigits: 8 }) : '•••••'} TC
              </p>
            </div>
            <div className="text-right">
              <p className="text-green-100">العائد السنوي</p>
              <p className="text-2xl font-bold">5%</p>
              <p className="text-green-100 mt-1">المدة المتبقية</p>
              <p className="text-lg">90 يوم</p>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default WalletOverview