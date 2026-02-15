import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { MagnifyingGlassIcon, PlusIcon } from '@heroicons/react/24/outline'
import Card from '../components/common/Card'
import Button from '../components/common/Button'
import Table from '../components/common/Table'
import Pagination from '../components/common/Pagination'
import { LeadStatusBadge } from '../components/common/Badge'
import Badge from '../components/common/Badge'
import Input from '../components/common/Input'
import Modal from '../components/common/Modal'
import { leadsApi } from '../services/api'
import type { Lead } from '../types'

function formatCurrency(cents?: number) {
  if (!cents) return '-'
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(cents / 100)
}

export default function BuyerLeads() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const [search, setSearch] = useState('')
  const [showAddModal, setShowAddModal] = useState(false)

  const page = parseInt(searchParams.get('page') || '1')
  const pageSize = 50

  const filters = {
    is_cash_buyer: searchParams.get('is_cash_buyer') === 'true' ? true : undefined,
    min_properties_purchased: searchParams.get('min_properties_purchased') 
      ? parseInt(searchParams.get('min_properties_purchased')!) 
      : undefined,
    search: searchParams.get('search') || undefined,
    sort_by: searchParams.get('sort_by') || 'created_at',
    sort_order: (searchParams.get('sort_order') as 'asc' | 'desc') || 'desc',
  }

  const { data, isLoading } = useQuery({
    queryKey: ['buyer-leads', filters, page, pageSize],
    queryFn: () => leadsApi.listBuyers({ ...filters, page, page_size: pageSize }),
  })

  const updateFilters = (newFilters: Record<string, unknown>) => {
    const params = new URLSearchParams(searchParams)
    params.set('page', '1')
    
    Object.entries(newFilters).forEach(([key, value]) => {
      if (value === undefined || value === '') {
        params.delete(key)
      } else {
        params.set(key, String(value))
      }
    })
    
    setSearchParams(params)
  }

  const handleSearch = () => {
    updateFilters({ search })
  }

  const columns = [
    {
      key: 'name',
      header: 'Name',
      render: (lead: Lead) => (
        <div>
          <div className="font-medium text-gray-900">{lead.contact_name || lead.owner?.name || '-'}</div>
          {lead.owner?.owner_type === 'corporate' && (
            <Badge color="purple" size="sm">LLC/Corp</Badge>
          )}
        </div>
      ),
    },
    {
      key: 'status',
      header: 'Status',
      render: (lead: Lead) => <LeadStatusBadge status={lead.status} />,
    },
    {
      key: 'properties',
      header: 'Properties',
      render: (lead: Lead) => (
        <div className="text-center font-medium">{lead.properties_purchased}</div>
      ),
    },
    {
      key: 'total_value',
      header: 'Total Invested',
      render: (lead: Lead) => formatCurrency(lead.total_purchase_value),
    },
    {
      key: 'criteria',
      header: 'Buy Criteria',
      render: (lead: Lead) => {
        const criteria = lead.buyer_criteria
        if (!criteria) return '-'
        return (
          <div className="text-sm">
            {criteria.min_price && criteria.max_price && (
              <div>{formatCurrency(criteria.min_price)} - {formatCurrency(criteria.max_price)}</div>
            )}
            {criteria.property_types?.length > 0 && (
              <div className="text-gray-500">{criteria.property_types.join(', ')}</div>
            )}
          </div>
        )
      },
    },
    {
      key: 'cash_buyer',
      header: 'Cash',
      render: (lead: Lead) => (
        lead.buyer_criteria?.cash_buyer ? (
          <Badge color="green" size="sm">Cash Buyer</Badge>
        ) : '-'
      ),
    },
    {
      key: 'contact',
      header: 'Contact',
      render: (lead: Lead) => (
        <div className="text-sm">
          {lead.primary_phone && <div>{lead.primary_phone}</div>}
          {lead.primary_email && <div className="text-gray-500">{lead.primary_email}</div>}
        </div>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Buyer Leads</h1>
          <p className="text-gray-500 mt-1">
            {data?.total.toLocaleString() || 0} buyers
          </p>
        </div>
        <Button onClick={() => setShowAddModal(true)}>
          <PlusIcon className="h-5 w-5 mr-2" />
          Add Buyer
        </Button>
      </div>

      {/* Quick Filters */}
      <div className="flex gap-4 flex-wrap">
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            className="h-4 w-4 rounded border-gray-300 text-primary-600"
            checked={filters.is_cash_buyer === true}
            onChange={(e) => updateFilters({ is_cash_buyer: e.target.checked || undefined })}
          />
          <span className="text-sm">Cash Buyers Only</span>
        </label>
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            className="h-4 w-4 rounded border-gray-300 text-primary-600"
            checked={filters.min_properties_purchased === 2}
            onChange={(e) => updateFilters({ min_properties_purchased: e.target.checked ? 2 : undefined })}
          />
          <span className="text-sm">Repeat Buyers (2+)</span>
        </label>
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            className="h-4 w-4 rounded border-gray-300 text-primary-600"
            checked={filters.min_properties_purchased === 5}
            onChange={(e) => updateFilters({ min_properties_purchased: e.target.checked ? 5 : undefined })}
          />
          <span className="text-sm">Active Investors (5+)</span>
        </label>
      </div>

      {/* Search */}
      <div className="flex gap-4">
        <div className="flex-1 flex gap-2">
          <Input
            placeholder="Search by name..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
          />
          <Button variant="outline" onClick={handleSearch}>
            <MagnifyingGlassIcon className="h-5 w-5" />
          </Button>
        </div>
      </div>

      {/* Table */}
      <Card padding="none">
        <Table
          columns={columns}
          data={data?.items || []}
          keyExtractor={(l) => l.id}
          onRowClick={(l) => navigate(`/leads/${l.id}`)}
          loading={isLoading}
          sortBy={filters.sort_by}
          sortOrder={filters.sort_order}
          onSort={(key) => {
            const newOrder = filters.sort_by === key && filters.sort_order === 'desc' ? 'asc' : 'desc'
            updateFilters({ sort_by: key, sort_order: newOrder })
          }}
          emptyMessage="No buyer leads found."
        />
        {data && data.total > 0 && (
          <Pagination
            page={page}
            totalPages={data.total_pages}
            totalItems={data.total}
            pageSize={pageSize}
            onPageChange={(newPage) => {
              const params = new URLSearchParams(searchParams)
              params.set('page', String(newPage))
              setSearchParams(params)
            }}
          />
        )}
      </Card>

      {/* Add Buyer Modal */}
      <Modal
        isOpen={showAddModal}
        onClose={() => setShowAddModal(false)}
        title="Add Buyer Lead"
        size="lg"
      >
        <div className="space-y-4">
          <Input label="Name" placeholder="Enter buyer name" />
          <Input label="Phone" placeholder="Enter phone number" />
          <Input label="Email" placeholder="Enter email address" />
          
          <div className="grid grid-cols-2 gap-4">
            <Input label="Min Budget" type="number" placeholder="Minimum" />
            <Input label="Max Budget" type="number" placeholder="Maximum" />
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">Property Types</label>
            <div className="flex gap-2 flex-wrap">
              {['SFR', 'Multi-Family', 'Land'].map((type) => (
                <label key={type} className="flex items-center gap-2">
                  <input type="checkbox" className="rounded border-gray-300 text-primary-600" />
                  <span className="text-sm">{type}</span>
                </label>
              ))}
            </div>
          </div>
          
          <label className="flex items-center gap-2">
            <input type="checkbox" className="rounded border-gray-300 text-primary-600" />
            <span className="text-sm font-medium">Cash Buyer</span>
          </label>
          
          <div className="flex justify-end gap-3 pt-4">
            <Button variant="outline" onClick={() => setShowAddModal(false)}>Cancel</Button>
            <Button>Add Buyer</Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
