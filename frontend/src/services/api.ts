import axios from 'axios'
import type {
  Property,
  PropertyListResponse,
  PropertyFilters,
  Lead,
  LeadListResponse,
  LeadFilters,
  Deal,
  DealListResponse,
  SavedList,
  DashboardMetrics,
  OutreachAttempt,
  SkipTraceData,
} from '../types'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

const api = axios.create({
  baseURL: `${API_URL}/api`,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Properties API
export const propertiesApi = {
  list: async (filters: PropertyFilters & { page?: number; page_size?: number }) => {
    const params = new URLSearchParams()
    
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        if (Array.isArray(value)) {
          params.append(key, value.join(','))
        } else {
          params.append(key, String(value))
        }
      }
    })
    
    const { data } = await api.get<PropertyListResponse>(`/properties?${params}`)
    return data
  },

  get: async (id: number) => {
    const { data } = await api.get<Property>(`/properties/${id}`)
    return data
  },

  create: async (property: Partial<Property>) => {
    const { data } = await api.post<Property>('/properties', property)
    return data
  },

  update: async (id: number, property: Partial<Property>) => {
    const { data } = await api.patch<Property>(`/properties/${id}`, property)
    return data
  },

  delete: async (id: number) => {
    await api.delete(`/properties/${id}`)
  },

  getFilterOptions: async () => {
    const { data } = await api.get<{
      zip_codes: string[]
      cities: string[]
      neighborhoods: string[]
    }>('/properties/filter-options')
    return data
  },
}

// Leads API
export const leadsApi = {
  listSellers: async (filters: LeadFilters & { page?: number; page_size?: number }) => {
    const params = new URLSearchParams()
    
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        if (Array.isArray(value)) {
          params.append(key, value.join(','))
        } else {
          params.append(key, String(value))
        }
      }
    })
    
    const { data } = await api.get<LeadListResponse>(`/leads/sellers?${params}`)
    return data
  },

  listBuyers: async (filters: LeadFilters & { page?: number; page_size?: number }) => {
    const params = new URLSearchParams()
    
    Object.entries(filters).forEach(([key, value]) => {
      if (value !== undefined && value !== null && value !== '') {
        if (Array.isArray(value)) {
          params.append(key, value.join(','))
        } else {
          params.append(key, String(value))
        }
      }
    })
    
    const { data } = await api.get<LeadListResponse>(`/leads/buyers?${params}`)
    return data
  },

  get: async (id: number) => {
    const { data } = await api.get<Lead>(`/leads/${id}`)
    return data
  },

  create: async (lead: Partial<Lead>) => {
    const { data } = await api.post<Lead>('/leads', lead)
    return data
  },

  createBulk: async (propertyIds: number[], source?: string) => {
    const { data } = await api.post<Lead[]>('/leads/bulk', {
      property_ids: propertyIds,
      lead_type: 'seller',
      source,
    })
    return data
  },

  update: async (id: number, lead: Partial<Lead>) => {
    const { data } = await api.patch<Lead>(`/leads/${id}`, lead)
    return data
  },

  delete: async (id: number) => {
    await api.delete(`/leads/${id}`)
  },

  updateSkipTrace: async (id: number, data: SkipTraceData) => {
    await api.post(`/leads/${id}/skip-trace`, data)
  },

  getPipelineCounts: async (leadType: 'seller' | 'buyer' = 'seller') => {
    const { data } = await api.get<Record<string, number>>(`/leads/pipeline-counts?lead_type=${leadType}`)
    return data
  },

  getFollowUpsDue: async (daysAhead: number = 7) => {
    const { data } = await api.get<{ leads: Lead[]; count: number }>(`/leads/follow-ups-due?days_ahead=${daysAhead}`)
    return data
  },

  logActivity: async (leadId: number, activity: Partial<OutreachAttempt>) => {
    const { data } = await api.post<OutreachAttempt>(`/leads/${leadId}/activities`, activity)
    return data
  },

  quickLog: async (leadId: number, channel: string, outcome: string, notes?: string, followUpDays?: number) => {
    const { data } = await api.post<OutreachAttempt>(`/leads/${leadId}/quick-log`, {
      channel,
      outcome,
      notes,
      schedule_follow_up_days: followUpDays,
    })
    return data
  },
}

// Deals API
export const dealsApi = {
  list: async (params?: { page?: number; page_size?: number; statuses?: string }) => {
    const { data } = await api.get<DealListResponse>('/deals', { params })
    return data
  },

  get: async (id: number) => {
    const { data } = await api.get<Deal>(`/deals/${id}`)
    return data
  },

  create: async (deal: Partial<Deal>) => {
    const { data } = await api.post<Deal>('/deals', deal)
    return data
  },

  update: async (id: number, deal: Partial<Deal>) => {
    const { data } = await api.patch<Deal>(`/deals/${id}`, deal)
    return data
  },

  delete: async (id: number) => {
    await api.delete(`/deals/${id}`)
  },

  getPipelineCounts: async () => {
    const { data } = await api.get<Record<string, number>>('/deals/pipeline-counts')
    return data
  },

  getMetrics: async (startDate?: string, endDate?: string) => {
    const params: Record<string, string> = {}
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    
    const { data } = await api.get('/deals/metrics', { params })
    return data
  },
}

// Lists API
export const listsApi = {
  list: async (listType?: string) => {
    const params = listType ? { list_type: listType } : {}
    const { data } = await api.get<SavedList[]>('/lists', { params })
    return data
  },

  get: async (id: number) => {
    const { data } = await api.get<SavedList>(`/lists/${id}`)
    return data
  },

  getItems: async (id: number, page: number = 1, pageSize: number = 50) => {
    const { data } = await api.get(`/lists/${id}/items`, {
      params: { page, page_size: pageSize },
    })
    return data
  },

  create: async (list: Partial<SavedList>) => {
    const { data } = await api.post<SavedList>('/lists', list)
    return data
  },

  update: async (id: number, list: Partial<SavedList>) => {
    const { data } = await api.patch<SavedList>(`/lists/${id}`, list)
    return data
  },

  delete: async (id: number) => {
    await api.delete(`/lists/${id}`)
  },

  addItems: async (id: number, itemIds: number[]) => {
    await api.post(`/lists/${id}/add-items`, itemIds)
  },

  removeItems: async (id: number, itemIds: number[]) => {
    await api.post(`/lists/${id}/remove-items`, itemIds)
  },
}

// Analytics API
export const analyticsApi = {
  getDashboard: async () => {
    const { data } = await api.get<DashboardMetrics>('/analytics/dashboard')
    return data
  },

  getSellerMetrics: async () => {
    const { data } = await api.get('/analytics/sellers')
    return data
  },

  getBuyerMetrics: async () => {
    const { data } = await api.get('/analytics/buyers')
    return data
  },

  getDealMetrics: async (startDate?: string, endDate?: string) => {
    const params: Record<string, string> = {}
    if (startDate) params.start_date = startDate
    if (endDate) params.end_date = endDate
    
    const { data } = await api.get('/analytics/deals', { params })
    return data
  },

  getHeatmap: async () => {
    const { data } = await api.get('/analytics/heatmap')
    return data
  },
}

// Import API
export const importApi = {
  upload: async (file: File) => {
    const formData = new FormData()
    formData.append('file', file)
    
    const { data } = await api.post('/import/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
  },

  preview: async (fileId: string, rows: number = 10) => {
    const { data } = await api.get(`/import/preview/${fileId}`, {
      params: { rows },
    })
    return data
  },

  importProperties: async (
    fileId: string,
    mappings: Array<{ source: string; target: string }>,
    county: string = 'Marion',
    state: string = 'IN'
  ) => {
    const formData = new FormData()
    formData.append('file_id', fileId)
    formData.append('mappings', JSON.stringify(mappings))
    formData.append('county', county)
    formData.append('state', state)
    
    const { data } = await api.post('/import/properties', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
    return data
  },

  deleteFile: async (fileId: string) => {
    await api.delete(`/import/files/${fileId}`)
  },
}

export default api
