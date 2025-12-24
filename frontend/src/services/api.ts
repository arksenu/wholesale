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
  maxContentLength: Infinity,
  maxBodyLength: Infinity,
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
  upload: async (file: File, onProgress?: (percent: number) => void) => {
    const formData = new FormData()
    formData.append('file', file, file.name)
    
    // Use XMLHttpRequest for better large file handling
    return new Promise((resolve, reject) => {
      const xhr = new XMLHttpRequest()
      
      xhr.open('POST', `${API_URL}/api/import/upload`)
      xhr.timeout = 600000 // 10 minutes
      
      // Track upload progress
      xhr.upload.onprogress = (event) => {
        if (event.lengthComputable && onProgress) {
          const percent = Math.round((event.loaded / event.total) * 100)
          onProgress(percent)
        }
      }
      
      xhr.onload = () => {
        console.log('Upload response:', xhr.status, xhr.responseText)
        if (xhr.status >= 200 && xhr.status < 300) {
          try {
            resolve(JSON.parse(xhr.responseText))
          } catch {
            resolve(xhr.responseText)
          }
        } else {
          let errorMsg = `Upload failed: ${xhr.status}`
          try {
            const errorData = JSON.parse(xhr.responseText)
            errorMsg = errorData.detail || errorMsg
          } catch {}
          reject(new Error(errorMsg))
        }
      }
      
      xhr.onerror = (e) => {
        console.error('XHR error event:', e)
        reject(new Error('Network error - check if the file contains special characters'))
      }
      
      xhr.ontimeout = () => {
        reject(new Error('Upload timed out - file may be too large'))
      }
      
      console.log('Sending XHR request to:', `${API_URL}/api/import/upload`)
      xhr.send(formData)
    })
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
    
    console.log('Starting import with mappings:', mappings)
    
    const { data } = await api.post('/import/properties', formData, {
      headers: { 'Content-Type': 'multipart/form-data' },
      timeout: 1800000, // 30 minutes for large imports
    })
    return data
  },

  deleteFile: async (fileId: string) => {
    await api.delete(`/import/files/${fileId}`)
  },
}

export default api
