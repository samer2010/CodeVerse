import React, { useState, useEffect } from 'react'
import { Wallet, CreditCard, TrendingUp, PieChart, Users, Target } from 'lucide-react'

// Components
import {
  WalletOverview,
  InvestmentPortfolio,
  LoanManagement,
  CrowdfundingSection,
  FinancialAnalytics
} from '../components/techfinance'

interface TechFinancePageProps {}

const TechFinancePage: React.FC<TechFinancePageProps> = () => {
  const [activeTab, setActiveTab] = useState('wallet')
  const [walletData, setWalletData] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Simulate API call to fetch wallet data
    const fetchWalletData = async () => {
      setLoading(true)
      try {
        // TODO: Replace with actual API call
        const mockWalletData = {
          techcoin_balance: 1250.456789,
          usd_balance: 5000.00,
          btc_balance: 0.025678,
          eth_balance: 1.234567,
          staked_balance: 500.000000,
          staking_rewards: 25.123456,
          is_locked: false,
          withdrawal_limit_24h: 10000.00
        }
        setWalletData(mockWalletData)
      } catch (error) {
        console.error('Error fetching wallet data:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchWalletData()
  }, [])

  const tabs = [
    { id: 'wallet', label: 'المحفظة', icon: Wallet },
    { id: 'investments', label: 'الاستثمارات', icon: TrendingUp },
    { id: 'loans', label: 'القروض', icon: CreditCard },
    { id: 'crowdfunding', label: 'التمويل الجماعي', icon: Users },
    { id: 'analytics', label: 'التحليلات', icon: PieChart }
  ]

  const renderActiveTab = () => {
    switch (activeTab) {
      case 'wallet':
        return <WalletOverview walletData={walletData} loading={loading} />
      case 'investments':
        return <InvestmentPortfolio portfolioData={null} loading={false} />
      case 'loans':
        return <LoanManagement loanData={null} loading={false} />
      case 'crowdfunding':
        return <CrowdfundingSection crowdfundingData={null} loading={false} />
      case 'analytics':
        return <FinancialAnalytics analyticsData={null} loading={false} />
      default:
        return <WalletOverview walletData={walletData} loading={loading} />
    }
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900 text-right">
            نظام TechFinance المتقدم
          </h1>
          <p className="mt-2 text-lg text-gray-600 text-right">
            إدارة شاملة للأموال، الاستثمارات، القروض، والتمويل الجماعي
          </p>
        </div>

        {/* Navigation Tabs */}
        <div className="mb-8">
          <div className="border-b border-gray-200">
            <nav className="-mb-px flex space-x-8 justify-end" aria-label="Tabs">
              {tabs.map((tab) => {
                const IconComponent = tab.icon
                return (
                  <button
                    key={tab.id}
                    onClick={() => setActiveTab(tab.id)}
                    className={`
                      group inline-flex items-center py-4 px-1 border-b-2 font-medium text-sm
                      ${activeTab === tab.id
                        ? 'border-blue-500 text-blue-600'
                        : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                      }
                    `}
                  >
                    <IconComponent
                      className={`
                        -ml-0.5 mr-2 h-5 w-5
                        ${activeTab === tab.id ? 'text-blue-500' : 'text-gray-400 group-hover:text-gray-500'}
                      `}
                    />
                    <span>{tab.label}</span>
                  </button>
                )
              })}
            </nav>
          </div>
        </div>

        {/* Content */}
        <div className="bg-white rounded-lg shadow-lg">
          {renderActiveTab()}
        </div>

        {/* Quick Stats */}
        <div className="mt-8 grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-4">
          <div className="bg-white overflow-hidden shadow rounded-lg">
            <div className="p-5">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <Wallet className="h-6 w-6 text-gray-400" />
                </div>
                <div className="ml-5 w-0 flex-1 text-right">
                  <dl>
                    <dt className="text-sm font-medium text-gray-500 truncate">إجمالي الأصول</dt>
                    <dd className="text-lg font-medium text-gray-900">
                      {walletData ? `$${(walletData.usd_balance + walletData.techcoin_balance * 0.25).toLocaleString()}` : '...'}
                    </dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white overflow-hidden shadow rounded-lg">
            <div className="p-5">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <TrendingUp className="h-6 w-6 text-green-400" />
                </div>
                <div className="ml-5 w-0 flex-1 text-right">
                  <dl>
                    <dt className="text-sm font-medium text-gray-500 truncate">العائد الشهري</dt>
                    <dd className="text-lg font-medium text-green-600">+2.5%</dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white overflow-hidden shadow rounded-lg">
            <div className="p-5">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <Target className="h-6 w-6 text-blue-400" />
                </div>
                <div className="ml-5 w-0 flex-1 text-right">
                  <dl>
                    <dt className="text-sm font-medium text-gray-500 truncate">الأهداف المحققة</dt>
                    <dd className="text-lg font-medium text-gray-900">3/5</dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white overflow-hidden shadow rounded-lg">
            <div className="p-5">
              <div className="flex items-center">
                <div className="flex-shrink-0">
                  <PieChart className="h-6 w-6 text-purple-400" />
                </div>
                <div className="ml-5 w-0 flex-1 text-right">
                  <dl>
                    <dt className="text-sm font-medium text-gray-500 truncate">التنويع</dt>
                    <dd className="text-lg font-medium text-gray-900">78%</dd>
                  </dl>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default TechFinancePage