import { useState } from 'react'
import { useQuery } from '@tanstack/react-query'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { 
  FunnelIcon, 
  MapIcon, 
  TableCellsIcon,
  MagnifyingGlassIcon,
  PlusIcon,
  ArrowDownTrayIcon,
} from '@heroicons/react/24/outline'
import Card from '../components/common/Card'
import Button from '../components/common/Button'
import Table from '../components/common/Table'
import Pagination from '../components/common/Pagination'
import Badge from '../components/common/Badge'
import Input from '../components/common/Input'
import PropertyFiltersPanel from '../components/properties/PropertyFiltersPanel'
import { propertiesApi, leadsApi } from '../services/api'
import type { Property, PropertyFilters } from '../types'
import toast from 'react-hot-toast'

function formatCurrency(cents?: number) {
  if (!cents) return '-'
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(cents / 100)
}

export default function Properties() {
  const navigate = useNavigate()
  const [searchParams, setSearchParams] = useSearchParams()
  const [showFilters, setShowFilters] = useState(true)
  const [viewMode, setViewMode] = useState<'table' | 'map'>('table')
  const [selectedIds, setSelectedIds] = useState<Set<number | string>>(new Set())
  const [search, setSearch] = useState('')

  const page = parseInt(searchParams.get('page') || '1')
  const pageSize = 50

  // Parse filters from URL
  const filters: PropertyFilters = {
    is_absentee: searchParams.get('is_absentee') === 'true' ? true : undefined,
    is_out_of_state_absentee: searchParams.get('is_out_of_state_absentee') === 'true' ? true : undefined,
    is_high_equity: searchParams.get('is_high_equity') === 'true' ? true : undefined,
    is_free_and_clear: searchParams.get('is_free_and_clear') === 'true' ? true : undefined,
    is_tax_delinquent: searchParams.get('is_tax_delinquent') === 'true' ? true : undefined,
    has_code_violations: searchParams.get('has_code_violations') === 'true' ? true : undefined,
    is_tired_landlord: searchParams.get('is_tired_landlord') === 'true' ? true : undefined,
    is_corporate_owned: searchParams.get('is_corporate_owned') === 'true' ? true : undefined,
    is_trust_owned: searchParams.get('is_trust_owned') === 'true' ? true : undefined,
    is_individual_owner: searchParams.get('is_individual_owner') === 'true' ? true : undefined,
    min_estimated_value: searchParams.get('min_estimated_value') ? parseInt(searchParams.get('min_estimated_value')!) : undefined,
    max_estimated_value: searchParams.get('max_estimated_value') ? parseInt(searchParams.get('max_estimated_value')!) : undefined,
    min_bedrooms: searchParams.get('min_bedrooms') ? parseInt(searchParams.get('min_bedrooms')!) : undefined,
    max_bedrooms: searchParams.get('max_bedrooms') ? parseInt(searchParams.get('max_bedrooms')!) : undefined,
    min_equity_percent: searchParams.get('min_equity_percent') ? parseInt(searchParams.get('min_equity_percent')!) : undefined,
    zip_codes: searchParams.get('zip_codes')?.split(',').filter(Boolean),
    search: searchParams.get('search') || undefined,
    sort_by: searchParams.get('sort_by') || 'created_at',
    sort_order: (searchParams.get('sort_order') as 'asc' | 'desc') || 'desc',
  }

  const { data, isLoading } = useQuery({
    queryKey: ['properties', filters, page, pageSize],
    queryFn: () => propertiesApi.list({ ...filters, page, page_size: pageSize }),
  })

  const { data: filterOptions } = useQuery({
    queryKey: ['property-filter-options'],
    queryFn: propertiesApi.getFilterOptions,
  })

  const updateFilters = (newFilters: Partial<PropertyFilters>) => {
    const params = new URLSearchParams(searchParams)
    params.set('page', '1')
    
    Object.entries(newFilters).forEach(([key, value]) => {
      if (value === undefined || value === '' || (Array.isArray(value) && value.length === 0)) {
        params.delete(key)
      } else if (Array.isArray(value)) {
        params.set(key, value.join(','))
      } else {
        params.set(key, String(value))
      }
    })
    
    setSearchParams(params)
  }

  const handleSearch = () => {
    updateFilters({ search })
  }

  const handleCreateLeads = async () => {
    if (selectedIds.size === 0) {
      toast.error('Select properties to create leads')
      return
    }
    
    try {
      const propertyIds = Array.from(selectedIds).map(id => Number(id))
      await leadsApi.createBulk(propertyIds, 'property_list')
      toast.success(`Created ${propertyIds.length} leads`)
      setSelectedIds(new Set())
    } catch (error) {
      toast.error('Failed to create leads')
    }
  }

  const columns = [
    {
      key: 'address',
      header: 'Address',
      sortable: true,
      render: (property: Property) => (
        <div>
          <div className="font-medium text-gray-900">{property.address}</div>
          <div className="text-sm text-gray-500">
            {property.city}, {property.state} {property.zip_code}
          </div>
        </div>
      ),
    },
    {
      key: 'owner',
      header: 'Owner',
      render: (property: Property) => (
        <div>
          <div className="text-gray-900">{property.owner?.name || '-'}</div>
          <div className="flex gap-1 flex-wrap mt-1">
            {property.owner?.is_absentee && (
              <Badge color="yellow" size="sm">Absentee</Badge>
            )}
            {property.owner?.is_out_of_state && (
              <Badge color="yellow" size="sm">Out of State</Badge>
            )}
          </div>
        </div>
      ),
    },
    {
      key: 'property_type',
      header: 'Type',
      render: (property: Property) => (
        <span className="capitalize">{property.property_type?.replace('_', ' ') || '-'}</span>
      ),
    },
    {
      key: 'beds_baths',
      header: 'Beds/Baths',
      render: (property: Property) => (
        <span>
          {property.bedrooms || '-'} / {property.bathrooms || '-'}
        </span>
      ),
    },
    {
      key: 'sqft',
      header: 'Sqft',
      sortable: true,
      render: (property: Property) => (
        <span>{property.sqft?.toLocaleString() || '-'}</span>
      ),
    },
    {
      key: 'estimated_value',
      header: 'Est. Value',
      sortable: true,
      render: (property: Property) => (
        <span className="font-medium">{formatCurrency(property.estimated_market_value)}</span>
      ),
    },
    {
      key: 'equity',
      header: 'Equity',
      sortable: true,
      render: (property: Property) => (
        <div>
          <div className="font-medium">{formatCurrency(property.estimated_equity)}</div>
          {property.equity_percentage != null && (
            <div className="text-sm text-gray-500">{Number(property.equity_percentage).toFixed(0)}%</div>
          )}
        </div>
      ),
    },
    {
      key: 'flags',
      header: 'Flags',
      render: (property: Property) => (
        <div className="flex gap-1 flex-wrap">
          {property.is_free_and_clear && <Badge color="green" size="sm">Free & Clear</Badge>}
          {property.is_tax_delinquent && <Badge color="red" size="sm">Tax Del.</Badge>}
          {property.has_code_violations && <Badge color="yellow" size="sm">Violations</Badge>}
        </div>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Properties</h1>
          <p className="text-gray-500 mt-1">
            {data?.total.toLocaleString() || 0} properties found
          </p>
        </div>
        <div className="flex gap-3">
          <Button
            variant="outline"
            onClick={() => setShowFilters(!showFilters)}
          >
            <FunnelIcon className="h-5 w-5 mr-2" />
            Filters
          </Button>
          <div className="flex border rounded-lg overflow-hidden">
            <button
              className={`px-3 py-2 ${viewMode === 'table' ? 'bg-primary-50 text-primary-600' : 'text-gray-500'}`}
              onClick={() => setViewMode('table')}
            >
              <TableCellsIcon className="h-5 w-5" />
            </button>
            <button
              className={`px-3 py-2 ${viewMode === 'map' ? 'bg-primary-50 text-primary-600' : 'text-gray-500'}`}
              onClick={() => setViewMode('map')}
            >
              <MapIcon className="h-5 w-5" />
            </button>
          </div>
        </div>
      </div>

      <div className="flex gap-6">
        {/* Filters Sidebar */}
        {showFilters && (
          <div className="w-80 flex-shrink-0">
            <PropertyFiltersPanel
              filters={filters}
              filterOptions={filterOptions}
              onFiltersChange={updateFilters}
            />
          </div>
        )}

        {/* Main Content */}
        <div className="flex-1 min-w-0">
          {/* Search and Actions */}
          <div className="flex gap-4 mb-4">
            <div className="flex-1 flex gap-2">
              <Input
                placeholder="Search by address or owner..."
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                onKeyDown={(e) => e.key === 'Enter' && handleSearch()}
              />
              <Button variant="outline" onClick={handleSearch}>
                <MagnifyingGlassIcon className="h-5 w-5" />
              </Button>
            </div>
            {selectedIds.size > 0 && (
              <Button onClick={handleCreateLeads}>
                <PlusIcon className="h-5 w-5 mr-2" />
                Create {selectedIds.size} Leads
              </Button>
            )}
            <Button variant="outline">
              <ArrowDownTrayIcon className="h-5 w-5 mr-2" />
              Export
            </Button>
          </div>

          {/* Table */}
          <Card padding="none">
            <Table
              columns={columns}
              data={data?.items || []}
              keyExtractor={(p) => p.id}
              onRowClick={(p) => navigate(`/properties/${p.id}`)}
              loading={isLoading}
              selectedIds={selectedIds}
              onSelect={setSelectedIds}
              sortBy={filters.sort_by}
              sortOrder={filters.sort_order}
              onSort={(key) => {
                const newOrder = filters.sort_by === key && filters.sort_order === 'desc' ? 'asc' : 'desc'
                updateFilters({ sort_by: key, sort_order: newOrder })
              }}
              emptyMessage="No properties found. Import data to get started."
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
        </div>
      </div>
    </div>
  )
}
