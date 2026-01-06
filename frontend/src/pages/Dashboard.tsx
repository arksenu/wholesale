import { useQuery } from '@tanstack/react-query'
import { Link } from 'react-router-dom'
import { 
  BuildingOfficeIcon, 
  UserGroupIcon, 
  CurrencyDollarIcon,
  PhoneIcon,
  CalendarIcon,
} from '@heroicons/react/24/outline'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts'
import Card, { CardHeader } from '../components/common/Card'
import Button from '../components/common/Button'
import { analyticsApi } from '../services/api'

function formatCurrency(cents: number) {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(cents / 100)
}

const COLORS = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']

export default function Dashboard() {
  const { data: metrics, isLoading } = useQuery({
    queryKey: ['dashboard-metrics'],
    queryFn: analyticsApi.getDashboard,
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  const stats = [
    {
      name: 'Total Properties',
      value: metrics?.properties.total.toLocaleString() || '0',
      icon: BuildingOfficeIcon,
      href: '/properties',
      color: 'bg-blue-500',
    },
    {
      name: 'Seller Leads',
      value: metrics?.seller_leads.total.toLocaleString() || '0',
      icon: UserGroupIcon,
      href: '/leads/sellers',
      color: 'bg-green-500',
    },
    {
      name: 'Active Deals',
      value: Object.values(metrics?.deals.by_status || {})
        .reduce((a, b) => a + b, 0)
        .toLocaleString(),
      icon: CurrencyDollarIcon,
      href: '/deals',
      color: 'bg-purple-500',
    },
    {
      name: 'Follow-ups Due',
      value: metrics?.seller_leads.follow_ups_due.toLocaleString() || '0',
      icon: CalendarIcon,
      href: '/leads/sellers?needs_follow_up=true',
      color: 'bg-yellow-500',
    },
  ]

  const pipelineData = metrics?.seller_leads.by_status 
    ? Object.entries(metrics.seller_leads.by_status).map(([status, count]) => ({
        name: status.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase()),
        value: count,
      }))
    : []

  const monthlyData = metrics?.deals.monthly_trend || []

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500 mt-1">Welcome to your wholesale real estate CRM</p>
        </div>
        <div className="flex gap-3">
          <Link to="/import">
            <Button variant="outline">Import Data</Button>
          </Link>
          <Link to="/properties">
            <Button>Find Leads</Button>
          </Link>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat) => (
          <Link key={stat.name} to={stat.href}>
            <Card className="hover:shadow-md transition-shadow">
              <div className="flex items-center">
                <div className={`p-3 rounded-lg ${stat.color}`}>
                  <stat.icon className="h-6 w-6 text-white" />
                </div>
                <div className="ml-4">
                  <p className="text-sm font-medium text-gray-500">{stat.name}</p>
                  <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
                </div>
              </div>
            </Card>
          </Link>
        ))}
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Lead Pipeline */}
        <Card>
          <CardHeader title="Lead Pipeline" description="Current lead distribution by status" />
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <PieChart>
                <Pie
                  data={pipelineData}
                  cx="50%"
                  cy="50%"
                  innerRadius={60}
                  outerRadius={80}
                  paddingAngle={5}
                  dataKey="value"
                  label={({ name, value }) => `${name}: ${value}`}
                >
                  {pipelineData.map((_, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </div>
        </Card>

        {/* Monthly Deals */}
        <Card>
          <CardHeader title="Deals Closed" description="Monthly deal performance" />
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={monthlyData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="month" />
                <YAxis />
                <Tooltip 
                  formatter={(value: number, name: string) => [
                    name === 'total_fees' ? formatCurrency(value) : value,
                    name === 'total_fees' ? 'Revenue' : 'Deals'
                  ]}
                />
                <Bar dataKey="count" fill="#3b82f6" name="Deals" />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      {/* Quick Stats */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        {/* Property Breakdown */}
        <Card>
          <CardHeader title="Property Highlights" />
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Absentee Owners</span>
              <span className="font-semibold">{metrics?.properties.absentee.toLocaleString() || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">High Equity (40%+)</span>
              <span className="font-semibold">{metrics?.properties.high_equity.toLocaleString() || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Free & Clear</span>
              <span className="font-semibold">{metrics?.properties.free_and_clear.toLocaleString() || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Tax Delinquent</span>
              <span className="font-semibold">{metrics?.properties.tax_delinquent.toLocaleString() || 0}</span>
            </div>
          </div>
        </Card>

        {/* Lead Performance */}
        <Card>
          <CardHeader title="Lead Performance" />
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Contact Rate</span>
              <span className="font-semibold">{Number(metrics?.seller_leads.contact_rate || 0).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Appointment Rate</span>
              <span className="font-semibold">{Number(metrics?.seller_leads.appointment_rate || 0).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Contract Rate</span>
              <span className="font-semibold">{Number(metrics?.seller_leads.contract_rate || 0).toFixed(1)}%</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">With Phone</span>
              <span className="font-semibold">{metrics?.seller_leads.with_phone.toLocaleString() || 0}</span>
            </div>
          </div>
        </Card>

        {/* Deal Stats */}
        <Card>
          <CardHeader title="This Month" />
          <div className="space-y-3">
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Deals Closed</span>
              <span className="font-semibold">{metrics?.deals.closed_this_month || 0}</span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Total Revenue</span>
              <span className="font-semibold text-green-600">
                {formatCurrency(metrics?.deals.total_fees_this_month || 0)}
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Avg Assignment Fee</span>
              <span className="font-semibold">
                {formatCurrency(metrics?.deals.average_fee || 0)}
              </span>
            </div>
            <div className="flex justify-between items-center">
              <span className="text-gray-600">Buyer Leads</span>
              <span className="font-semibold">{metrics?.buyer_leads.verified || 0} verified</span>
            </div>
          </div>
        </Card>
      </div>
    </div>
  )
}
