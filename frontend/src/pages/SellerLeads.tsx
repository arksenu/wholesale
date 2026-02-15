import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { 
  PhoneIcon, 
  EnvelopeIcon, 
  FunnelIcon,
  MagnifyingGlassIcon,
} from '@heroicons/react/24/outline'
import Card from '../components/common/Card'
import Button from '../components/common/Button'
import Table from '../components/common/Table'
import Pagination from '../components/common/Pagination'
import { LeadStatusBadge } from '../components/common/Badge'
import Badge from '../components/common/Badge'
import Input from '../components/common/Input'
import Modal from '../components/common/Modal'
import { leadsApi } from '../services/api'
import type { Lead, LeadStatus } from '../types'
import toast from 'react-hot-toast'

function formatCurrency(cents?: number) {
  if (!cents) return '-'
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(cents / 100)
}

function formatDate(dateStr?: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleDateString()
}

const STATUS_OPTIONS: LeadStatus[] = [
  'new', 'attempting_contact', 'contacted', 'appointment_set', 
  'offer_made', 'under_contract', 'closed', 'dead', 'do_not_contact'
]

export default function SellerLeads() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [searchParams, setSearchParams] = useSearchParams()
  const [search, setSearch] = useState('')
  const [showLogModal, setShowLogModal] = useState(false)
  const [selectedLead, setSelectedLead] = useState<Lead | null>(null)

  const page = parseInt(searchParams.get('page') || '1')
  const pageSize = 50

  const filters = {
    statuses: searchParams.get('statuses')?.split(',').filter(Boolean) as LeadStatus[] | undefined,
    has_phone: searchParams.get('has_phone') === 'true' ? true : undefined,
    needs_follow_up: searchParams.get('needs_follow_up') === 'true' ? true : undefined,
    never_contacted: searchParams.get('never_contacted') === 'true' ? true : undefined,
    search: searchParams.get('search') || undefined,
    sort_by: searchParams.get('sort_by') || 'created_at',
    sort_order: (searchParams.get('sort_order') as 'asc' | 'desc') || 'desc',
  }

  const { data, isLoading } = useQuery({
    queryKey: ['seller-leads', filters, page, pageSize],
    queryFn: () => leadsApi.listSellers({ ...filters, page, page_size: pageSize }),
  })

  const { data: pipelineCounts } = useQuery({
    queryKey: ['seller-pipeline-counts'],
    queryFn: () => leadsApi.getPipelineCounts('seller'),
  })

  const updateStatusMutation = useMutation({
    mutationFn: ({ id, status }: { id: number; status: LeadStatus }) => 
      leadsApi.update(id, { status }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['seller-leads'] })
      queryClient.invalidateQueries({ queryKey: ['seller-pipeline-counts'] })
      toast.success('Status updated')
    },
    onError: () => {
      toast.error('Failed to update status')
    },
  })

  const quickLogMutation = useMutation({
    mutationFn: ({ leadId, channel, outcome, notes }: { 
      leadId: number; 
      channel: string; 
      outcome: string;
      notes?: string;
    }) => leadsApi.quickLog(leadId, channel, outcome, notes),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['seller-leads'] })
      setShowLogModal(false)
      setSelectedLead(null)
      toast.success('Activity logged')
    },
    onError: () => {
      toast.error('Failed to log activity')
    },
  })

  const updateFilters = (newFilters: Record<string, unknown>) => {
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

  const handleQuickLog = (lead: Lead) => {
    setSelectedLead(lead)
    setShowLogModal(true)
  }

  const columns = [
    {
      key: 'property',
      header: 'Property',
      render: (lead: Lead) => (
        <div>
          <div className="font-medium text-gray-900">{lead.property?.address || '-'}</div>
          <div className="text-sm text-gray-500">
            {lead.property?.city}, {lead.property?.zip_code}
          </div>
        </div>
      ),
    },
    {
      key: 'contact',
      header: 'Contact',
      render: (lead: Lead) => (
        <div>
          <div className="text-gray-900">{lead.contact_name || lead.owner?.name || '-'}</div>
          <div className="flex gap-2 mt-1">
            {lead.has_phone && (
              <span className="text-green-600">
                <PhoneIcon className="h-4 w-4 inline" />
              </span>
            )}
            {lead.has_email && (
              <span className="text-blue-600">
                <EnvelopeIcon className="h-4 w-4 inline" />
              </span>
            )}
          </div>
        </div>
      ),
    },
    {
      key: 'status',
      header: 'Status',
      render: (lead: Lead) => <LeadStatusBadge status={lead.status} />,
    },
    {
      key: 'equity',
      header: 'Equity',
      render: (lead: Lead) => (
        <div>
          <div className="font-medium">{formatCurrency(lead.property?.estimated_equity)}</div>
          {lead.property?.equity_percentage != null && (
            <div className="text-sm text-gray-500">{Number(lead.property.equity_percentage).toFixed(0)}%</div>
          )}
        </div>
      ),
    },
    {
      key: 'attempts',
      header: 'Attempts',
      render: (lead: Lead) => (
        <div className="text-center">
          <div className="font-medium">{lead.total_attempts}</div>
        </div>
      ),
    },
    {
      key: 'last_contact',
      header: 'Last Contact',
      render: (lead: Lead) => formatDate(lead.last_contact_date),
    },
    {
      key: 'follow_up',
      header: 'Follow Up',
      render: (lead: Lead) => {
        if (!lead.next_follow_up_date) return '-'
        const isOverdue = new Date(lead.next_follow_up_date) < new Date()
        return (
          <span className={isOverdue ? 'text-red-600 font-medium' : ''}>
            {formatDate(lead.next_follow_up_date)}
          </span>
        )
      },
    },
    {
      key: 'actions',
      header: 'Actions',
      render: (lead: Lead) => (
        <div className="flex gap-2" onClick={(e) => e.stopPropagation()}>
          <Button size="sm" variant="outline" onClick={() => handleQuickLog(lead)}>
            Log
          </Button>
          {lead.primary_phone && (
            <a href={`tel:${lead.primary_phone}`}>
              <Button size="sm" variant="ghost">
                <PhoneIcon className="h-4 w-4" />
              </Button>
            </a>
          )}
        </div>
      ),
    },
  ]

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Seller Leads</h1>
          <p className="text-gray-500 mt-1">
            {data?.total.toLocaleString() || 0} leads
          </p>
        </div>
      </div>

      {/* Pipeline Stats */}
      <div className="flex gap-2 flex-wrap">
        {STATUS_OPTIONS.map((status) => (
          <button
            key={status}
            onClick={() => {
              const currentStatuses = filters.statuses || []
              const newStatuses = currentStatuses.includes(status)
                ? currentStatuses.filter(s => s !== status)
                : [...currentStatuses, status]
              updateFilters({ statuses: newStatuses })
            }}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-colors ${
              filters.statuses?.includes(status)
                ? 'bg-primary-100 text-primary-700'
                : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
            }`}
          >
            {status.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
            <span className="ml-1.5 text-xs">
              ({pipelineCounts?.[status] || 0})
            </span>
          </button>
        ))}
      </div>

      {/* Quick Filters */}
      <div className="flex gap-4 flex-wrap">
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            className="h-4 w-4 rounded border-gray-300 text-primary-600"
            checked={filters.has_phone === true}
            onChange={(e) => updateFilters({ has_phone: e.target.checked || undefined })}
          />
          <span className="text-sm">Has Phone</span>
        </label>
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            className="h-4 w-4 rounded border-gray-300 text-primary-600"
            checked={filters.needs_follow_up === true}
            onChange={(e) => updateFilters({ needs_follow_up: e.target.checked || undefined })}
          />
          <span className="text-sm">Needs Follow Up</span>
        </label>
        <label className="flex items-center gap-2 cursor-pointer">
          <input
            type="checkbox"
            className="h-4 w-4 rounded border-gray-300 text-primary-600"
            checked={filters.never_contacted === true}
            onChange={(e) => updateFilters({ never_contacted: e.target.checked || undefined })}
          />
          <span className="text-sm">Never Contacted</span>
        </label>
      </div>

      {/* Search */}
      <div className="flex gap-4">
        <div className="flex-1 flex gap-2">
          <Input
            placeholder="Search by address or name..."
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
          emptyMessage="No leads found. Create leads from the Properties page."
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

      {/* Quick Log Modal */}
      <Modal
        isOpen={showLogModal}
        onClose={() => {
          setShowLogModal(false)
          setSelectedLead(null)
        }}
        title="Log Activity"
      >
        {selectedLead && (
          <QuickLogForm
            lead={selectedLead}
            onSubmit={(data) => {
              quickLogMutation.mutate({
                leadId: selectedLead.id,
                channel: data.channel,
                outcome: data.outcome,
                notes: data.notes,
              })
            }}
            loading={quickLogMutation.isPending}
          />
        )}
      </Modal>
    </div>
  )
}

function QuickLogForm({ 
  lead, 
  onSubmit, 
  loading 
}: { 
  lead: Lead
  onSubmit: (data: { channel: string; outcome: string; notes?: string }) => void
  loading: boolean
}) {
  const [channel, setChannel] = useState('call')
  const [outcome, setOutcome] = useState('')
  const [notes, setNotes] = useState('')

  const outcomes = {
    call: [
      { value: 'no_answer', label: 'No Answer' },
      { value: 'left_voicemail', label: 'Left Voicemail' },
      { value: 'wrong_number', label: 'Wrong Number' },
      { value: 'spoke_not_interested', label: 'Spoke - Not Interested' },
      { value: 'spoke_follow_up', label: 'Spoke - Follow Up' },
      { value: 'spoke_appointment', label: 'Spoke - Set Appointment' },
    ],
    sms: [
      { value: 'sent', label: 'Sent' },
      { value: 'replied', label: 'Replied' },
      { value: 'stop_request', label: 'Stop Request' },
    ],
    email: [
      { value: 'sent', label: 'Sent' },
      { value: 'replied', label: 'Replied' },
    ],
  }

  return (
    <div className="space-y-4">
      <div>
        <p className="text-sm text-gray-500">Property</p>
        <p className="font-medium">{lead.property?.address}</p>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Channel</label>
        <div className="flex gap-2">
          {['call', 'sms', 'email'].map((ch) => (
            <button
              key={ch}
              onClick={() => {
                setChannel(ch)
                setOutcome('')
              }}
              className={`px-4 py-2 rounded-lg text-sm font-medium ${
                channel === ch
                  ? 'bg-primary-100 text-primary-700'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {ch.toUpperCase()}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Outcome</label>
        <div className="grid grid-cols-2 gap-2">
          {outcomes[channel as keyof typeof outcomes]?.map((o) => (
            <button
              key={o.value}
              onClick={() => setOutcome(o.value)}
              className={`px-3 py-2 rounded-lg text-sm ${
                outcome === o.value
                  ? 'bg-primary-100 text-primary-700 ring-2 ring-primary-500'
                  : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
              }`}
            >
              {o.label}
            </button>
          ))}
        </div>
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Notes</label>
        <textarea
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
          rows={3}
          placeholder="Add notes..."
        />
      </div>

      <div className="flex justify-end gap-3">
        <Button
          onClick={() => onSubmit({ channel, outcome, notes })}
          disabled={!outcome || loading}
          loading={loading}
        >
          Log Activity
        </Button>
      </div>
    </div>
  )
}
