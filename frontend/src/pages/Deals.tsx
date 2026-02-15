import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { PlusIcon } from '@heroicons/react/24/outline'
import Card from '../components/common/Card'
import Button from '../components/common/Button'
import { DealStatusBadge } from '../components/common/Badge'
import Modal from '../components/common/Modal'
import { dealsApi } from '../services/api'
import type { Deal, DealStatus } from '../types'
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

const STAGES: DealStatus[] = ['negotiating', 'under_contract', 'assigned', 'closed']

export default function Deals() {
  const queryClient = useQueryClient()
  const [showDealModal, setShowDealModal] = useState(false)
  const [selectedDeal, setSelectedDeal] = useState<Deal | null>(null)

  const { data, isLoading } = useQuery({
    queryKey: ['deals'],
    queryFn: () => dealsApi.list({ page: 1, page_size: 100 }),
  })

  const { data: pipelineCounts } = useQuery({
    queryKey: ['deal-pipeline-counts'],
    queryFn: dealsApi.getPipelineCounts,
  })

  const updateMutation = useMutation({
    mutationFn: ({ id, status }: { id: number; status: DealStatus }) =>
      dealsApi.update(id, { status }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['deals'] })
      queryClient.invalidateQueries({ queryKey: ['deal-pipeline-counts'] })
      toast.success('Deal updated')
    },
    onError: () => {
      toast.error('Failed to update deal')
    },
  })

  const deals = data?.items || []

  const dealsByStage = STAGES.reduce((acc, stage) => {
    acc[stage] = deals.filter((d) => d.status === stage)
    return acc
  }, {} as Record<DealStatus, Deal[]>)

  const handleDragStart = (e: React.DragEvent, deal: Deal) => {
    e.dataTransfer.setData('dealId', String(deal.id))
  }

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault()
  }

  const handleDrop = (e: React.DragEvent, status: DealStatus) => {
    e.preventDefault()
    const dealId = parseInt(e.dataTransfer.getData('dealId'))
    updateMutation.mutate({ id: dealId, status })
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Deals Pipeline</h1>
          <p className="text-gray-500 mt-1">
            {deals.length} active deals
          </p>
        </div>
        <Button onClick={() => setShowDealModal(true)}>
          <PlusIcon className="h-5 w-5 mr-2" />
          New Deal
        </Button>
      </div>

      {/* Kanban Board */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 overflow-x-auto">
        {STAGES.map((stage) => (
          <div
            key={stage}
            className="min-w-[280px]"
            onDragOver={handleDragOver}
            onDrop={(e) => handleDrop(e, stage)}
          >
            <div className="bg-gray-100 rounded-lg p-4">
              <div className="flex items-center justify-between mb-4">
                <h3 className="font-semibold text-gray-900 capitalize">
                  {stage.replace('_', ' ')}
                </h3>
                <span className="text-sm text-gray-500">
                  {pipelineCounts?.[stage] || 0}
                </span>
              </div>
              
              <div className="space-y-3">
                {dealsByStage[stage]?.map((deal) => (
                  <div
                    key={deal.id}
                    draggable
                    onDragStart={(e) => handleDragStart(e, deal)}
                    onClick={() => setSelectedDeal(deal)}
                    className="bg-white rounded-lg p-4 shadow-sm cursor-pointer hover:shadow-md transition-shadow"
                  >
                    <div className="font-medium text-gray-900 mb-2">
                      {deal.property?.address || 'No address'}
                    </div>
                    
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div>
                        <span className="text-gray-500">Purchase:</span>
                        <span className="ml-1 font-medium">
                          {formatCurrency(deal.purchase_price)}
                        </span>
                      </div>
                      <div>
                        <span className="text-gray-500">Fee:</span>
                        <span className="ml-1 font-medium text-green-600">
                          {formatCurrency(deal.assignment_fee)}
                        </span>
                      </div>
                    </div>
                    
                    {deal.close_date && (
                      <div className="text-xs text-gray-400 mt-2">
                        Close: {formatDate(deal.close_date)}
                      </div>
                    )}
                  </div>
                ))}
                
                {dealsByStage[stage]?.length === 0 && (
                  <div className="text-center py-8 text-gray-400 text-sm">
                    No deals in this stage
                  </div>
                )}
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Deal Detail Modal */}
      <Modal
        isOpen={!!selectedDeal}
        onClose={() => setSelectedDeal(null)}
        title="Deal Details"
        size="lg"
      >
        {selectedDeal && (
          <div className="space-y-4">
            <div className="flex items-center justify-between">
              <div>
                <h3 className="text-lg font-semibold">{selectedDeal.property?.address}</h3>
                <p className="text-gray-500">
                  {selectedDeal.property?.city}, {selectedDeal.property?.zip_code}
                </p>
              </div>
              <DealStatusBadge status={selectedDeal.status} />
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div>
                <p className="text-sm text-gray-500">Purchase Price</p>
                <p className="text-xl font-bold">{formatCurrency(selectedDeal.purchase_price)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Assignment Fee</p>
                <p className="text-xl font-bold text-green-600">
                  {formatCurrency(selectedDeal.assignment_fee)}
                </p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Contract Date</p>
                <p className="font-medium">{formatDate(selectedDeal.contract_date)}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Close Date</p>
                <p className="font-medium">{formatDate(selectedDeal.close_date)}</p>
              </div>
            </div>

            {selectedDeal.title_company && (
              <div>
                <p className="text-sm text-gray-500">Title Company</p>
                <p className="font-medium">{selectedDeal.title_company}</p>
              </div>
            )}

            {selectedDeal.notes && (
              <div>
                <p className="text-sm text-gray-500">Notes</p>
                <p className="text-gray-700">{selectedDeal.notes}</p>
              </div>
            )}

            <div className="flex justify-end gap-3 pt-4">
              <Button variant="outline" onClick={() => setSelectedDeal(null)}>
                Close
              </Button>
              <Button>Edit Deal</Button>
            </div>
          </div>
        )}
      </Modal>

      {/* New Deal Modal */}
      <Modal
        isOpen={showDealModal}
        onClose={() => setShowDealModal(false)}
        title="Create New Deal"
        size="lg"
      >
        <div className="space-y-4">
          <p className="text-gray-500">
            To create a new deal, go to a lead's detail page and click "Create Deal".
          </p>
          <div className="flex justify-end">
            <Button variant="outline" onClick={() => setShowDealModal(false)}>
              Close
            </Button>
          </div>
        </div>
      </Modal>
    </div>
  )
}
