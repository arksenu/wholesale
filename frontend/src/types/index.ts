// Property Types
export type PropertyType = 'sfr' | 'multi_family' | 'condo' | 'townhouse' | 'land' | 'commercial' | 'mobile_home' | 'other'

export interface OwnerPhone {
  number: string
  type?: string
  dnc?: boolean
}

export interface OwnerEmail {
  address: string
  status?: string
}

export interface Owner {
  id: number
  name: string
  owner_type: string
  is_absentee: boolean
  is_out_of_state: boolean
  mailing_address?: string
  mailing_city?: string
  mailing_state?: string
  mailing_zip?: string
  property_count: number
  phone?: string
  email?: string
  phones?: OwnerPhone[]
  emails?: OwnerEmail[]
  is_litigator?: boolean
  contact_obtained?: boolean
}

export interface Transaction {
  id: number
  sale_date?: string
  sale_price?: number
  deed_type?: string
  grantor?: string
  grantee?: string
  is_cash_purchase: boolean
}

export interface Mortgage {
  id: number
  recording_date?: string
  original_amount?: number
  estimated_remaining_balance?: number
  lender_name?: string
  is_released: boolean
}

export interface Property {
  id: number
  parcel_id: string
  address: string
  city?: string
  state: string
  zip_code?: string
  county: string
  property_type?: PropertyType
  property_type_detail?: string
  bedrooms?: number
  bathrooms?: number
  sqft?: number
  lot_size_sqft?: number
  year_built?: number
  unit_count?: number
  assessed_value?: number
  land_value?: number
  improvement_value?: number
  estimated_market_value?: number
  latitude?: number
  longitude?: number
  is_vacant: boolean
  is_owner_occupied?: boolean
  has_code_violations: boolean
  is_tax_delinquent: boolean
  estimated_equity?: number
  equity_percentage?: number
  years_owned?: number
  is_free_and_clear: boolean
  // Investment analysis
  arv?: number
  arv_percentage?: number
  spread?: number
  // Loan info
  total_loan_balance?: number
  ltv_percentage?: number
  // Last sale
  last_sale_date?: string
  last_sale_price?: number
  // Foreclosure
  is_in_foreclosure?: boolean
  foreclosure_status?: string
  foreclosure_auction_date?: string
  foreclosure_recording_date?: string
  // MLS
  is_listed?: boolean
  mls_status?: string
  mls_listing_date?: string
  mls_listing_price?: number
  mls_days_on_market?: number
  // Meta
  list_source?: string
  tags?: string[]
  owner?: Owner
  transactions?: Transaction[]
  mortgages?: Mortgage[]
  created_at: string
  last_updated?: string
}

export interface PropertyListResponse {
  items: Property[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// Lead Types
export type LeadType = 'seller' | 'buyer'
export type LeadStatus = 
  | 'new' 
  | 'attempting_contact' 
  | 'contacted' 
  | 'appointment_set' 
  | 'offer_made' 
  | 'under_contract' 
  | 'closed' 
  | 'dead' 
  | 'do_not_contact'
  | 'verified'
  | 'sent_deals'
  | 'interested'
  | 'inactive'

export interface SkipTracePhone {
  number: string
  type: string
  carrier?: string
  status: string
}

export interface SkipTraceEmail {
  address: string
  status: string
}

export interface SkipTraceData {
  phones: SkipTracePhone[]
  emails: SkipTraceEmail[]
  additional_addresses: string[]
  relatives: Array<{
    name: string
    relationship?: string
    phones: string[]
  }>
}

export interface Lead {
  id: number
  lead_type: LeadType
  status: LeadStatus
  property?: Property
  owner?: Owner
  contact_name?: string
  source?: string
  skip_trace_status: string
  skip_trace_data?: SkipTraceData
  skip_trace_date?: string
  has_phone: boolean
  has_email: boolean
  primary_phone?: string
  primary_email?: string
  last_contact_date?: string
  next_follow_up_date?: string
  total_attempts: number
  notes?: string
  assigned_to?: string
  tags: string[]
  buyer_criteria?: BuyerCriteria
  properties_purchased: number
  total_purchase_value: number
  last_purchase_date?: string
  outreach_attempts?: OutreachAttempt[]
  created_at: string
  updated_at: string
}

export interface BuyerCriteria {
  min_price?: number
  max_price?: number
  property_types: string[]
  zip_codes: string[]
  cities: string[]
  min_beds?: number
  max_beds?: number
  min_baths?: number
  cash_buyer: boolean
  notes?: string
}

export interface LeadListResponse {
  items: Lead[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// Outreach Types
export type OutreachChannel = 'call' | 'sms' | 'email' | 'mail' | 'door_knock' | 'other'
export type OutreachOutcome = 
  | 'no_answer'
  | 'left_voicemail'
  | 'busy'
  | 'wrong_number'
  | 'disconnected'
  | 'spoke_not_interested'
  | 'spoke_follow_up'
  | 'spoke_appointment'
  | 'spoke_offer_made'
  | 'sent'
  | 'delivered'
  | 'replied'
  | 'stop_request'

export interface OutreachAttempt {
  id: number
  lead_id: number
  channel: OutreachChannel
  direction: 'inbound' | 'outbound'
  outcome?: OutreachOutcome
  phone_used?: string
  email_used?: string
  message_content?: string
  notes?: string
  duration_seconds?: number
  follow_up_date?: string
  timestamp: string
}

// Deal Types
export type DealStatus = 'negotiating' | 'under_contract' | 'assigned' | 'closed' | 'fell_through' | 'cancelled'

export interface Deal {
  id: number
  property?: Property
  seller_lead?: Lead
  buyer_lead?: Lead
  status: DealStatus
  purchase_price?: number
  assignment_fee?: number
  end_buyer_price?: number
  earnest_money?: number
  offer_date?: string
  contract_date?: string
  inspection_deadline?: string
  financing_deadline?: string
  close_date?: string
  actual_close_date?: string
  title_company?: string
  title_contact?: string
  title_phone?: string
  title_email?: string
  notes?: string
  fall_through_reason?: string
  profit: number
  days_to_close?: number
  created_at: string
  updated_at: string
}

export interface DealListResponse {
  items: Deal[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// Saved List Types
export type ListType = 'property' | 'seller' | 'buyer'

export interface SavedList {
  id: number
  name: string
  description?: string
  list_type: ListType
  filters: Record<string, unknown>
  is_static: boolean
  cached_count: number
  last_count_update?: string
  created_at: string
  updated_at: string
}

// Analytics Types
export interface DashboardMetrics {
  properties: {
    total: number
    absentee: number
    high_equity: number
    free_and_clear: number
    tax_delinquent: number
    value_distribution: Array<{ range: string; count: number }>
  }
  seller_leads: {
    total: number
    by_status: Record<string, number>
    with_phone: number
    contact_rate: number
    appointment_rate: number
    contract_rate: number
    by_source: Record<string, number>
    follow_ups_due: number
  }
  buyer_leads: {
    total: number
    verified: number
    active: number
  }
  deals: {
    by_status: Record<string, number>
    closed_this_month: number
    total_fees_this_month: number
    average_fee: number
    monthly_trend: Array<{ month: string; count: number; total_fees: number }>
  }
  outreach: {
    total: number
    by_channel: Record<string, number>
    by_outcome: Record<string, number>
  }
}

// Filter Types
export interface PropertyFilters {
  is_absentee?: boolean
  is_out_of_state_absentee?: boolean
  is_owner_occupied?: boolean
  is_vacant?: boolean
  is_high_equity?: boolean
  is_free_and_clear?: boolean
  is_tax_delinquent?: boolean
  has_code_violations?: boolean
  is_corporate_owned?: boolean
  is_trust_owned?: boolean
  is_individual_owner?: boolean
  is_tired_landlord?: boolean
  min_estimated_value?: number
  max_estimated_value?: number
  min_equity?: number
  max_equity?: number
  min_equity_percent?: number
  max_equity_percent?: number
  min_bedrooms?: number
  max_bedrooms?: number
  min_bathrooms?: number
  max_bathrooms?: number
  min_sqft?: number
  max_sqft?: number
  min_year_built?: number
  max_year_built?: number
  min_years_owned?: number
  max_years_owned?: number
  zip_codes?: string[]
  cities?: string[]
  property_types?: PropertyType[]
  search?: string
  sort_by?: string
  sort_order?: 'asc' | 'desc'
}

export interface LeadFilters {
  lead_type?: LeadType
  statuses?: LeadStatus[]
  sources?: string[]
  has_phone?: boolean
  has_email?: boolean
  skip_trace_status?: string
  never_contacted?: boolean
  needs_follow_up?: boolean
  assigned_to?: string
  unassigned?: boolean
  tags?: string[]
  zip_codes?: string[]
  cities?: string[]
  min_equity?: number
  max_equity?: number
  is_cash_buyer?: boolean
  min_properties_purchased?: number
  search?: string
  sort_by?: string
  sort_order?: 'asc' | 'desc'
}
