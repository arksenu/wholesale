import { useState } from 'react'
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { useNavigate } from 'react-router-dom'
import { 
  PlusIcon, 
  FolderIcon,
  TrashIcon,
  ArrowDownTrayIcon,
} from '@heroicons/react/24/outline'
import Card from '../components/common/Card'
import Button from '../components/common/Button'
import Badge from '../components/common/Badge'
import Modal from '../components/common/Modal'
import Input from '../components/common/Input'
import { listsApi } from '../services/api'
import type { SavedList, ListType } from '../types'
import toast from 'react-hot-toast'

function formatDate(dateStr?: string) {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleDateString()
}

export default function Lists() {
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [showCreateModal, setShowCreateModal] = useState(false)
  const [selectedList, setSelectedList] = useState<SavedList | null>(null)

  const { data: lists, isLoading } = useQuery({
    queryKey: ['saved-lists'],
    queryFn: () => listsApi.list(),
  })

  const deleteMutation = useMutation({
    mutationFn: (id: number) => listsApi.delete(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['saved-lists'] })
      toast.success('List deleted')
    },
    onError: () => {
      toast.error('Failed to delete list')
    },
  })

  const handleViewList = (list: SavedList) => {
    if (list.list_type === 'property') {
      // Build URL with filters
      const params = new URLSearchParams(list.filters as Record<string, string>)
      navigate(`/properties?${params}`)
    } else {
      navigate(`/leads/sellers?${new URLSearchParams(list.filters as Record<string, string>)}`)
    }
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
          <h1 className="text-2xl font-bold text-gray-900">Saved Lists</h1>
          <p className="text-gray-500 mt-1">
            {lists?.length || 0} saved lists
          </p>
        </div>
        <Button onClick={() => setShowCreateModal(true)}>
          <PlusIcon className="h-5 w-5 mr-2" />
          New List
        </Button>
      </div>

      {/* Lists Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {lists?.map((list) => (
          <Card key={list.id} className="hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between mb-4">
              <div className="flex items-center gap-3">
                <div className="h-10 w-10 rounded-lg bg-primary-100 flex items-center justify-center">
                  <FolderIcon className="h-5 w-5 text-primary-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-gray-900">{list.name}</h3>
                  <Badge color={list.list_type === 'property' ? 'blue' : 'green'} size="sm">
                    {list.list_type}
                  </Badge>
                </div>
              </div>
              <button
                onClick={(e) => {
                  e.stopPropagation()
                  deleteMutation.mutate(list.id)
                }}
                className="text-gray-400 hover:text-red-500"
              >
                <TrashIcon className="h-5 w-5" />
              </button>
            </div>

            {list.description && (
              <p className="text-sm text-gray-500 mb-4">{list.description}</p>
            )}

            <div className="flex items-center justify-between text-sm">
              <div>
                <span className="text-gray-500">Count:</span>
                <span className="ml-1 font-medium">{list.cached_count.toLocaleString()}</span>
              </div>
              <div className="text-gray-400">
                Updated {formatDate(list.last_count_update)}
              </div>
            </div>

            <div className="flex gap-2 mt-4">
              <Button 
                variant="outline" 
                size="sm" 
                className="flex-1"
                onClick={() => handleViewList(list)}
              >
                View
              </Button>
              <Button variant="outline" size="sm">
                <ArrowDownTrayIcon className="h-4 w-4" />
              </Button>
            </div>
          </Card>
        ))}

        {(!lists || lists.length === 0) && (
          <div className="col-span-full text-center py-12">
            <FolderIcon className="h-12 w-12 text-gray-300 mx-auto mb-4" />
            <p className="text-gray-500 mb-4">No saved lists yet</p>
            <p className="text-sm text-gray-400">
              Save filtered views from the Properties or Leads pages
            </p>
          </div>
        )}
      </div>

      {/* Create List Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title="Create New List"
      >
        <CreateListForm
          onSuccess={() => {
            setShowCreateModal(false)
            queryClient.invalidateQueries({ queryKey: ['saved-lists'] })
          }}
        />
      </Modal>
    </div>
  )
}

function CreateListForm({ onSuccess }: { onSuccess: () => void }) {
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [listType, setListType] = useState<ListType>('property')

  const createMutation = useMutation({
    mutationFn: (data: { name: string; description: string; list_type: ListType }) =>
      listsApi.create(data),
    onSuccess: () => {
      toast.success('List created')
      onSuccess()
    },
    onError: () => {
      toast.error('Failed to create list')
    },
  })

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!name.trim()) return
    
    createMutation.mutate({
      name: name.trim(),
      description: description.trim(),
      list_type: listType,
    })
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <Input
        label="List Name"
        value={name}
        onChange={(e) => setName(e.target.value)}
        placeholder="Enter list name"
        required
      />

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Description</label>
        <textarea
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          className="w-full rounded-lg border border-gray-300 px-3 py-2 text-sm"
          rows={3}
          placeholder="Optional description"
        />
      </div>

      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">List Type</label>
        <div className="flex gap-4">
          {(['property', 'seller', 'buyer'] as ListType[]).map((type) => (
            <label key={type} className="flex items-center gap-2 cursor-pointer">
              <input
                type="radio"
                name="listType"
                value={type}
                checked={listType === type}
                onChange={(e) => setListType(e.target.value as ListType)}
                className="h-4 w-4 text-primary-600"
              />
              <span className="capitalize">{type}</span>
            </label>
          ))}
        </div>
      </div>

      <div className="flex justify-end gap-3 pt-4">
        <Button type="submit" loading={createMutation.isPending}>
          Create List
        </Button>
      </div>
    </form>
  )
}
