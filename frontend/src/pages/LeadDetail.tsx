import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { 
  ArrowLeftIcon,
  PhoneIcon,
  EnvelopeIcon,
  PlusIcon,
  PencilIcon,
} from '@heroicons/react/24/outline'
import Card from '../components/common/Card'
import Button from '../components/common/Button'
import { LeadStatusBadge } from '../components/common/Badge'
import Badge from '../components/common/Badge'
import Input from '../components/common/Input'
import Modal from '../components/common/Modal'
import { leadsApi } from '../services/api'
import type { LeadStatus, SkipTraceData } from '../types'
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

function formatDateTime(dateStr?: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString()
}

const STATUS_OPTIONS: LeadStatus[] = [
  'new', 'attempting_contact', 'contacted', 'appointment_set', 
  'offer_made', 'under_contract', 'closed', 'dead', 'do_not_contact'
]

export default function LeadDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [showSkipTraceModal, setShowSkipTraceModal] = useState(false)

  const { data: lead, isLoading } = useQuery({
    queryKey: ['lead', id],
    queryFn: () => leadsApi.get(Number(id)),
    enabled: !!id,
  })

  const updateMutation = useMutation({
    mutationFn: (data: { status?: LeadStatus; notes?: string }) => 
      leadsApi.update(Number(id), data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['lead', id] })
      toast.success('Lead updated')
    },
    onError: () => {
      toast.error('Failed to update lead')
    },
  })

  const skipTraceMutation = useMutation({
    mutationFn: (data: SkipTraceData) => leadsApi.updateSkipTrace(Number(id), data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['lead', id] })
      setShowSkipTraceModal(false)
      toast.success('Skip trace data saved')
    },
    onError: () => {
      toast.error('Failed to save skip trace data')
    },
  })

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  if (!lead) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Lead not found</p>
        <Button variant="outline" onClick={() => navigate(-1)} className="mt-4">
          Go Back
        </Button>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate(-1)} className="text-gray-500 hover:text-gray-700">
            <ArrowLeftIcon className="h-5 w-5" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">
              {lead.contact_name || lead.owner?.name || 'Unknown'}
            </h1>
            <p className="text-gray-500">{lead.property?.address}</p>
          </div>
        </div>
        <div className="flex gap-3">
          {lead.primary_phone && (
            <a href={`tel:${lead.primary_phone}`}>
              <Button variant="outline">
                <PhoneIcon className="h-5 w-5 mr-2" />
                Call
              </Button>
            </a>
          )}
          <Button>Create Deal</Button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Lead Info */}
        <div className="lg:col-span-2 space-y-6">
          {/* Status */}
          <Card>
            <h2 className="text-lg font-semibold mb-4">Lead Status</h2>
            <div className="flex gap-2 flex-wrap">
              {STATUS_OPTIONS.map((status) => (
                <button
                  key={status}
                  onClick={() => updateMutation.mutate({ status })}
                  className={`px-3 py-2 rounded-lg text-sm font-medium transition-colors ${
                    lead.status === status
                      ? 'bg-primary-100 text-primary-700 ring-2 ring-primary-500'
                      : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                  }`}
                  disabled={updateMutation.isPending}
                >
                  {status.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
                </button>
              ))}
            </div>
          </Card>

          {/* Property Info */}
          {lead.property && (
            <Card>
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg font-semibold">Property</h2>
                <Button 
                  variant="ghost" 
                  size="sm"
                  onClick={() => navigate(`/properties/${lead.property?.id}`)}
                >
                  View Details
                </Button>
              </div>
              <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
                <div>
                  <p className="text-sm text-gray-500">Address</p>
                  <p className="font-medium">{lead.property.address}</p>
                  <p className="text-sm text-gray-500">
                    {lead.property.city}, {lead.property.zip_code}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Type</p>
                  <p className="font-medium capitalize">
                    {lead.property.property_type?.replace('_', ' ') || '-'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Beds/Baths</p>
                  <p className="font-medium">
                    {lead.property.bedrooms || '-'} / {lead.property.bathrooms || '-'}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Sqft</p>
                  <p className="font-medium">{lead.property.sqft?.toLocaleString() || '-'}</p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Est. Value</p>
                  <p className="font-medium text-primary-600">
                    {formatCurrency(lead.property.estimated_market_value)}
                  </p>
                </div>
                <div>
                  <p className="text-sm text-gray-500">Est. Equity</p>
                  <p className="font-medium text-green-600">
                    {formatCurrency(lead.property.estimated_equity)}
                    {lead.property.equity_percentage != null && (
                      <span className="text-gray-500 ml-1">
                        ({Number(lead.property.equity_percentage).toFixed(0)}%)
                      </span>
                    )}
                  </p>
                </div>
              </div>
            </Card>
          )}

          {/* Activity Timeline */}
          <Card>
            <h2 className="text-lg font-semibold mb-4">Activity History</h2>
            {lead.outreach_attempts && lead.outreach_attempts.length > 0 ? (
              <div className="space-y-4">
                {lead.outreach_attempts.map((attempt) => (
                  <div key={attempt.id} className="flex gap-4 pb-4 border-b last:border-0">
                    <div className="flex-shrink-0">
                      <div className={`h-10 w-10 rounded-full flex items-center justify-center ${
                        attempt.channel === 'call' ? 'bg-blue-100' :
                        attempt.channel === 'sms' ? 'bg-green-100' :
                        'bg-gray-100'
                      }`}>
                        {attempt.channel === 'call' ? (
                          <PhoneIcon className="h-5 w-5 text-blue-600" />
                        ) : (
                          <EnvelopeIcon className="h-5 w-5 text-green-600" />
                        )}
                      </div>
                    </div>
                    <div className="flex-1">
                      <div className="flex items-center gap-2">
                        <span className="font-medium capitalize">{attempt.channel}</span>
                        {attempt.outcome && (
                          <Badge color="gray" size="sm">
                            {attempt.outcome.replace(/_/g, ' ')}
                          </Badge>
                        )}
                      </div>
                      {attempt.notes && (
                        <p className="text-sm text-gray-600 mt-1">{attempt.notes}</p>
                      )}
                      <p className="text-xs text-gray-400 mt-1">
                        {formatDateTime(attempt.timestamp)}
                      </p>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p className="text-gray-500 text-center py-8">No activity yet</p>
            )}
          </Card>
        </div>

        {/* Sidebar */}
        <div className="space-y-6">
          {/* Contact Info */}
          <Card>
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg font-semibold">Contact Info</h2>
              <Button 
                variant="ghost" 
                size="sm"
                onClick={() => setShowSkipTraceModal(true)}
              >
                <PencilIcon className="h-4 w-4 mr-1" />
                Edit
              </Button>
            </div>
            
            <div className="space-y-4">
              <div>
                <p className="text-sm text-gray-500">Skip Trace Status</p>
                <Badge color={lead.skip_trace_status === 'complete' ? 'green' : 'gray'}>
                  {lead.skip_trace_status}
                </Badge>
              </div>

              {lead.skip_trace_data?.phones && lead.skip_trace_data.phones.length > 0 ? (
                <div>
                  <p className="text-sm text-gray-500 mb-2">Phone Numbers</p>
                  {lead.skip_trace_data.phones.map((phone, idx) => (
                    <div key={idx} className="flex items-center justify-between py-1">
                      <div>
                        <a 
                          href={`tel:${phone.number}`}
                          className="text-primary-600 hover:underline"
                        >
                          {phone.number}
                        </a>
                        <span className="text-xs text-gray-400 ml-2 capitalize">{phone.type}</span>
                      </div>
                      <Badge color={phone.status === 'valid' ? 'green' : 'gray'} size="sm">
                        {phone.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              ) : (
                <div>
                  <p className="text-sm text-gray-500">Phone Numbers</p>
                  <p className="text-gray-400">No phones on file</p>
                </div>
              )}

              {lead.skip_trace_data?.emails && lead.skip_trace_data.emails.length > 0 ? (
                <div>
                  <p className="text-sm text-gray-500 mb-2">Email Addresses</p>
                  {lead.skip_trace_data.emails.map((email, idx) => (
                    <div key={idx} className="flex items-center justify-between py-1">
                      <a 
                        href={`mailto:${email.address}`}
                        className="text-primary-600 hover:underline text-sm"
                      >
                        {email.address}
                      </a>
                      <Badge color={email.status === 'valid' ? 'green' : 'gray'} size="sm">
                        {email.status}
                      </Badge>
                    </div>
                  ))}
                </div>
              ) : (
                <div>
                  <p className="text-sm text-gray-500">Email Addresses</p>
                  <p className="text-gray-400">No emails on file</p>
                </div>
              )}
            </div>
          </Card>

          {/* Lead Stats */}
          <Card>
            <h2 className="text-lg font-semibold mb-4">Stats</h2>
            <div className="space-y-3">
              <div className="flex justify-between">
                <span className="text-gray-500">Total Attempts</span>
                <span className="font-medium">{lead.total_attempts}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Last Contact</span>
                <span className="font-medium">{formatDate(lead.last_contact_date)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Next Follow Up</span>
                <span className="font-medium">{formatDate(lead.next_follow_up_date)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Source</span>
                <span className="font-medium">{lead.source || '-'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-gray-500">Created</span>
                <span className="font-medium">{formatDate(lead.created_at)}</span>
              </div>
            </div>
          </Card>

          {/* Notes */}
          <Card>
            <h2 className="text-lg font-semibold mb-4">Notes</h2>
            <textarea
              className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
              rows={4}
              placeholder="Add notes about this lead..."
              defaultValue={lead.notes || ''}
              onBlur={(e) => {
                if (e.target.value !== lead.notes) {
                  updateMutation.mutate({ notes: e.target.value })
                }
              }}
            />
          </Card>
        </div>
      </div>

      {/* Skip Trace Modal */}
      <Modal
        isOpen={showSkipTraceModal}
        onClose={() => setShowSkipTraceModal(false)}
        title="Edit Skip Trace Data"
        size="lg"
      >
        <SkipTraceForm
          initialData={lead.skip_trace_data}
          onSubmit={(data) => skipTraceMutation.mutate(data)}
          loading={skipTraceMutation.isPending}
        />
      </Modal>
    </div>
  )
}

function SkipTraceForm({
  initialData,
  onSubmit,
  loading,
}: {
  initialData?: SkipTraceData
  onSubmit: (data: SkipTraceData) => void
  loading: boolean
}) {
  const [phones, setPhones] = useState(
    initialData?.phones || [{ number: '', type: 'mobile', status: 'unknown' }]
  )
  const [emails, setEmails] = useState(
    initialData?.emails || [{ address: '', status: 'unknown' }]
  )

  const handleSubmit = () => {
    onSubmit({
      phones: phones.filter(p => p.number),
      emails: emails.filter(e => e.address),
      additional_addresses: initialData?.additional_addresses || [],
      relatives: initialData?.relatives || [],
    })
  }

  return (
    <div className="space-y-6">
      {/* Phones */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <label className="text-sm font-medium text-gray-700">Phone Numbers</label>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setPhones([...phones, { number: '', type: 'mobile', status: 'unknown' }])}
          >
            <PlusIcon className="h-4 w-4 mr-1" />
            Add
          </Button>
        </div>
        {phones.map((phone, idx) => (
          <div key={idx} className="flex gap-2 mb-2">
            <Input
              placeholder="Phone number"
              value={phone.number}
              onChange={(e) => {
                const newPhones = [...phones]
                newPhones[idx].number = e.target.value
                setPhones(newPhones)
              }}
              className="flex-1"
            />
            <select
              value={phone.type}
              onChange={(e) => {
                const newPhones = [...phones]
                newPhones[idx].type = e.target.value
                setPhones(newPhones)
              }}
              className="rounded-lg border border-gray-300 px-3 py-2 text-sm"
            >
              <option value="mobile">Mobile</option>
              <option value="landline">Landline</option>
              <option value="voip">VoIP</option>
            </select>
          </div>
        ))}
      </div>

      {/* Emails */}
      <div>
        <div className="flex items-center justify-between mb-2">
          <label className="text-sm font-medium text-gray-700">Email Addresses</label>
          <Button
            variant="ghost"
            size="sm"
            onClick={() => setEmails([...emails, { address: '', status: 'unknown' }])}
          >
            <PlusIcon className="h-4 w-4 mr-1" />
            Add
          </Button>
        </div>
        {emails.map((email, idx) => (
          <div key={idx} className="mb-2">
            <Input
              placeholder="Email address"
              value={email.address}
              onChange={(e) => {
                const newEmails = [...emails]
                newEmails[idx].address = e.target.value
                setEmails(newEmails)
              }}
            />
          </div>
        ))}
      </div>

      <div className="flex justify-end gap-3 pt-4">
        <Button 
          onClick={handleSubmit} 
          disabled={loading}
          loading={loading}
        >
          Save Skip Trace Data
        </Button>
      </div>
    </div>
  )
}
