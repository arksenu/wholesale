import { useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { useQuery, useQueryClient } from '@tanstack/react-query'
import { 
  ArrowLeftIcon, 
  HomeIcon, 
  UserIcon, 
  CurrencyDollarIcon,
  DocumentTextIcon,
  PlusIcon,
  XMarkIcon,
  PhoneIcon,
  EnvelopeIcon,
  ChartBarIcon,
  ExclamationTriangleIcon,
  BuildingStorefrontIcon,
} from '@heroicons/react/24/outline'
import Card from '../components/common/Card'
import Button from '../components/common/Button'
import Badge from '../components/common/Badge'
import Input from '../components/common/Input'
import { propertiesApi, leadsApi } from '../services/api'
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

export default function PropertyDetail() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const queryClient = useQueryClient()
  const [isEditing, setIsEditing] = useState(false)
  const [editData, setEditData] = useState<{
    bedrooms?: number
    bathrooms?: number
    sqft?: number
    year_built?: number
    lot_size_sqft?: number
  }>({})

  const { data: property, isLoading } = useQuery({
    queryKey: ['property', id],
    queryFn: () => propertiesApi.get(Number(id)),
    enabled: !!id,
  })

  const handleEdit = () => {
    if (property) {
      setEditData({
        bedrooms: property.bedrooms,
        bathrooms: property.bathrooms,
        sqft: property.sqft,
        year_built: property.year_built,
        lot_size_sqft: property.lot_size_sqft,
      })
      setIsEditing(true)
    }
  }

  const handleCancelEdit = () => {
    setIsEditing(false)
    setEditData({})
  }

  const handleSaveEdit = async () => {
    if (!id) return
    try {
      await propertiesApi.update(Number(id), editData)
      toast.success('Property updated successfully')
      setIsEditing(false)
      queryClient.invalidateQueries({ queryKey: ['property', id] })
    } catch (error) {
      toast.error('Failed to update property')
    }
  }

  const handleCreateLead = async () => {
    if (!id) return
    try {
      await leadsApi.createBulk([Number(id)], 'property_detail')
      toast.success('Lead created successfully')
      navigate('/leads/sellers')
    } catch (error) {
      toast.error('Failed to create lead')
    }
  }

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  if (!property) {
    return (
      <div className="text-center py-12">
        <p className="text-gray-500">Property not found</p>
        <Button variant="outline" onClick={() => navigate('/properties')} className="mt-4">
          Back to Properties
        </Button>
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-4">
          <button onClick={() => navigate('/properties')} className="text-gray-500 hover:text-gray-700">
            <ArrowLeftIcon className="h-5 w-5" />
          </button>
          <div>
            <h1 className="text-2xl font-bold text-gray-900">{property.address}</h1>
            <p className="text-gray-500">
              {property.city}, {property.state} {property.zip_code}
            </p>
          </div>
        </div>
        <div className="flex gap-3">
          {isEditing ? (
            <>
              <Button variant="outline" onClick={handleCancelEdit}>
                <XMarkIcon className="h-5 w-5 mr-2" />
                Cancel
              </Button>
              <Button onClick={handleSaveEdit}>
                Save Changes
              </Button>
            </>
          ) : (
            <>
              <Button variant="outline" onClick={handleEdit}>Edit</Button>
              <Button onClick={handleCreateLead}>
                <PlusIcon className="h-5 w-5 mr-2" />
                Create Lead
              </Button>
            </>
          )}
        </div>
      </div>

      {/* Status Badges */}
      <div className="flex gap-2 flex-wrap">
        {property.owner?.is_absentee && <Badge color="yellow">Absentee Owner</Badge>}
        {property.owner?.is_out_of_state && <Badge color="yellow">Out of State</Badge>}
        {property.is_free_and_clear && <Badge color="green">Free & Clear</Badge>}
        {property.is_tax_delinquent && <Badge color="red">Tax Delinquent</Badge>}
        {property.has_code_violations && <Badge color="red">Code Violations</Badge>}
        {property.is_vacant && <Badge color="purple">Vacant</Badge>}
        {property.is_in_foreclosure && <Badge color="red">Foreclosure</Badge>}
        {property.is_listed && <Badge color="blue">Listed on MLS</Badge>}
        {property.list_source && <Badge color="gray">{property.list_source}</Badge>}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Property Details */}
        <Card className="lg:col-span-2">
          <div className="flex items-center gap-2 mb-4">
            <HomeIcon className="h-5 w-5 text-gray-400" />
            <h2 className="text-lg font-semibold">Property Details</h2>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            <div>
              <p className="text-sm text-gray-500">Parcel ID</p>
              <p className="font-medium">{property.parcel_id}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Property Type</p>
              <p className="font-medium capitalize">{property.property_type?.replace('_', ' ') || '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Year Built</p>
              {isEditing ? (
                <Input
                  type="number"
                  value={editData.year_built || ''}
                  onChange={(e) => setEditData({ ...editData, year_built: e.target.value ? parseInt(e.target.value) : undefined })}
                  className="mt-1"
                />
              ) : (
                <p className="font-medium">{property.year_built || '-'}</p>
              )}
            </div>
            <div>
              <p className="text-sm text-gray-500">Bedrooms</p>
              {isEditing ? (
                <Input
                  type="number"
                  value={editData.bedrooms || ''}
                  onChange={(e) => setEditData({ ...editData, bedrooms: e.target.value ? parseInt(e.target.value) : undefined })}
                  className="mt-1"
                />
              ) : (
                <p className="font-medium">{property.bedrooms || '-'}</p>
              )}
            </div>
            <div>
              <p className="text-sm text-gray-500">Bathrooms</p>
              {isEditing ? (
                <Input
                  type="number"
                  value={editData.bathrooms || ''}
                  onChange={(e) => setEditData({ ...editData, bathrooms: e.target.value ? parseFloat(e.target.value) : undefined })}
                  className="mt-1"
                />
              ) : (
                <p className="font-medium">{property.bathrooms || '-'}</p>
              )}
            </div>
            <div>
              <p className="text-sm text-gray-500">Sqft</p>
              {isEditing ? (
                <Input
                  type="number"
                  value={editData.sqft || ''}
                  onChange={(e) => setEditData({ ...editData, sqft: e.target.value ? parseInt(e.target.value) : undefined })}
                  className="mt-1"
                />
              ) : (
                <p className="font-medium">{property.sqft?.toLocaleString() || '-'}</p>
              )}
            </div>
            <div>
              <p className="text-sm text-gray-500">Lot Size</p>
              {isEditing ? (
                <Input
                  type="number"
                  value={editData.lot_size_sqft || ''}
                  onChange={(e) => setEditData({ ...editData, lot_size_sqft: e.target.value ? parseInt(e.target.value) : undefined })}
                  className="mt-1"
                />
              ) : (
                <p className="font-medium">{property.lot_size_sqft?.toLocaleString() || '-'} sqft</p>
              )}
            </div>
            <div>
              <p className="text-sm text-gray-500">County</p>
              <p className="font-medium">{property.county}</p>
            </div>
          </div>
        </Card>

        {/* Owner Info */}
        <Card>
          <div className="flex items-center gap-2 mb-4">
            <UserIcon className="h-5 w-5 text-gray-400" />
            <h2 className="text-lg font-semibold">Owner</h2>
          </div>
          {property.owner ? (
            <div className="space-y-3">
              <div>
                <p className="text-sm text-gray-500">Name</p>
                <p className="font-medium">{property.owner.name}</p>
              </div>
              <div>
                <p className="text-sm text-gray-500">Owner Type</p>
                <p className="font-medium capitalize">{property.owner.owner_type}</p>
              </div>
              {property.owner.mailing_address && (
                <div>
                  <p className="text-sm text-gray-500">Mailing Address</p>
                  <p className="font-medium">{property.owner.mailing_address}</p>
                </div>
              )}
              <div>
                <p className="text-sm text-gray-500">Properties Owned</p>
                <p className="font-medium">{property.owner.property_count}</p>
              </div>
            </div>
          ) : (
            <p className="text-gray-500">No owner information available</p>
          )}
        </Card>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Valuation */}
        <Card>
          <div className="flex items-center gap-2 mb-4">
            <CurrencyDollarIcon className="h-5 w-5 text-gray-400" />
            <h2 className="text-lg font-semibold">Valuation & Equity</h2>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-500">Estimated Value</p>
              <p className="text-xl font-bold text-primary-600">
                {formatCurrency(property.estimated_market_value)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Assessed Value</p>
              <p className="font-medium">{formatCurrency(property.assessed_value)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Estimated Equity</p>
              <p className="text-xl font-bold text-green-600">
                {formatCurrency(property.estimated_equity)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Equity %</p>
              <p className="font-medium">
                {property.equity_percentage ? `${Number(property.equity_percentage).toFixed(1)}%` : '-'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Land Value</p>
              <p className="font-medium">{formatCurrency(property.land_value)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Improvement Value</p>
              <p className="font-medium">{formatCurrency(property.improvement_value)}</p>
            </div>
          </div>
        </Card>

        {/* Ownership & Last Sale */}
        <Card>
          <div className="flex items-center gap-2 mb-4">
            <DocumentTextIcon className="h-5 w-5 text-gray-400" />
            <h2 className="text-lg font-semibold">Ownership History</h2>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-500">Years Owned</p>
              <p className="font-medium">
                {property.years_owned ? `${Number(property.years_owned).toFixed(1)} years` : '-'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Last Sale Date</p>
              <p className="font-medium">{property.last_sale_date ? formatDate(property.last_sale_date) : '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Last Sale Price</p>
              <p className="font-medium">{formatCurrency(property.last_sale_price)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Total Loan Balance</p>
              <p className="font-medium">{formatCurrency(property.total_loan_balance)}</p>
            </div>
          </div>
        </Card>
      </div>

      {/* Investment Analysis - only show if ARV data exists */}
      {(property.arv || property.spread) && (
        <Card>
          <div className="flex items-center gap-2 mb-4">
            <ChartBarIcon className="h-5 w-5 text-gray-400" />
            <h2 className="text-lg font-semibold">Investment Analysis</h2>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-sm text-gray-500">ARV (After Repair Value)</p>
              <p className="text-xl font-bold text-blue-600">{formatCurrency(property.arv)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Spread</p>
              <p className="text-xl font-bold text-green-600">{formatCurrency(property.spread)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">% of ARV</p>
              <p className="font-medium">
                {property.arv_percentage ? `${Number(property.arv_percentage).toFixed(0)}%` : '-'}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-500">LTV %</p>
              <p className="font-medium">
                {property.ltv_percentage ? `${Number(property.ltv_percentage).toFixed(1)}%` : '-'}
              </p>
            </div>
          </div>
        </Card>
      )}

      {/* MLS Listing Info - only show if listed */}
      {property.is_listed && (
        <Card>
          <div className="flex items-center gap-2 mb-4">
            <BuildingStorefrontIcon className="h-5 w-5 text-gray-400" />
            <h2 className="text-lg font-semibold">MLS Listing</h2>
            <Badge color="blue" size="sm">{property.mls_status || 'Active'}</Badge>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <div>
              <p className="text-sm text-gray-500">Listing Price</p>
              <p className="text-xl font-bold">{formatCurrency(property.mls_listing_price)}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Listed Date</p>
              <p className="font-medium">{property.mls_listing_date ? formatDate(property.mls_listing_date) : '-'}</p>
            </div>
            <div>
              <p className="text-sm text-gray-500">Days on Market</p>
              <p className="font-medium">{property.mls_days_on_market ?? '-'}</p>
            </div>
          </div>
        </Card>
      )}

      {/* Foreclosure Info - only show if in foreclosure */}
      {property.is_in_foreclosure && (
        <Card className="border-red-200 bg-red-50">
          <div className="flex items-center gap-2 mb-4">
            <ExclamationTriangleIcon className="h-5 w-5 text-red-500" />
            <h2 className="text-lg font-semibold text-red-700">Foreclosure Status</h2>
          </div>
          <div className="grid grid-cols-2 md:grid-cols-3 gap-4">
            <div>
              <p className="text-sm text-gray-500">Status</p>
              <p className="font-medium capitalize">{property.foreclosure_status || 'In Foreclosure'}</p>
            </div>
            {property.foreclosure_auction_date && (
              <div>
                <p className="text-sm text-gray-500">Auction Date</p>
                <p className="font-medium text-red-600">{formatDate(property.foreclosure_auction_date)}</p>
              </div>
            )}
            {property.foreclosure_recording_date && (
              <div>
                <p className="text-sm text-gray-500">Recording Date</p>
                <p className="font-medium">{formatDate(property.foreclosure_recording_date)}</p>
              </div>
            )}
          </div>
        </Card>
      )}

      {/* Owner Contact Info - only show if phones or emails exist */}
      {property.owner && (property.owner.phones?.length > 0 || property.owner.emails?.length > 0 || property.owner.phone || property.owner.email) && (
        <Card>
          <div className="flex items-center gap-2 mb-4">
            <PhoneIcon className="h-5 w-5 text-gray-400" />
            <h2 className="text-lg font-semibold">Owner Contact Info</h2>
            {property.owner.contact_obtained && <Badge color="green" size="sm">Verified</Badge>}
            {property.owner.is_litigator && <Badge color="red" size="sm">Litigator</Badge>}
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {/* Phones */}
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2 flex items-center gap-1">
                <PhoneIcon className="h-4 w-4" /> Phone Numbers
              </h3>
              {property.owner.phones && property.owner.phones.length > 0 ? (
                <div className="space-y-2">
                  {property.owner.phones.map((phone, idx) => (
                    <div key={idx} className="flex items-center gap-2">
                      <a href={`tel:${phone.number}`} className="text-primary-600 hover:underline font-medium">
                        {phone.number}
                      </a>
                      {phone.type && <Badge color="gray" size="sm">{phone.type}</Badge>}
                      {phone.dnc && <Badge color="red" size="sm">DNC</Badge>}
                    </div>
                  ))}
                </div>
              ) : property.owner.phone ? (
                <a href={`tel:${property.owner.phone}`} className="text-primary-600 hover:underline font-medium">
                  {property.owner.phone}
                </a>
              ) : (
                <p className="text-gray-400">No phone numbers</p>
              )}
            </div>
            
            {/* Emails */}
            <div>
              <h3 className="text-sm font-medium text-gray-700 mb-2 flex items-center gap-1">
                <EnvelopeIcon className="h-4 w-4" /> Email Addresses
              </h3>
              {property.owner.emails && property.owner.emails.length > 0 ? (
                <div className="space-y-2">
                  {property.owner.emails.map((email, idx) => (
                    <div key={idx}>
                      <a href={`mailto:${email.address}`} className="text-primary-600 hover:underline">
                        {email.address}
                      </a>
                    </div>
                  ))}
                </div>
              ) : property.owner.email ? (
                <a href={`mailto:${property.owner.email}`} className="text-primary-600 hover:underline">
                  {property.owner.email}
                </a>
              ) : (
                <p className="text-gray-400">No email addresses</p>
              )}
            </div>
          </div>
        </Card>
      )}

      {/* Transaction History */}
      {property.transactions && property.transactions.length > 0 && (
        <Card>
          <h2 className="text-lg font-semibold mb-4">Transaction History</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Date</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Price</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Deed Type</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Grantor</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Grantee</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Cash</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {property.transactions.map((tx) => (
                  <tr key={tx.id}>
                    <td className="px-4 py-3 text-sm">{formatDate(tx.sale_date)}</td>
                    <td className="px-4 py-3 text-sm font-medium">{formatCurrency(tx.sale_price)}</td>
                    <td className="px-4 py-3 text-sm capitalize">{tx.deed_type?.replace('_', ' ') || '-'}</td>
                    <td className="px-4 py-3 text-sm">{tx.grantor || '-'}</td>
                    <td className="px-4 py-3 text-sm">{tx.grantee || '-'}</td>
                    <td className="px-4 py-3 text-sm">
                      {tx.is_cash_purchase ? <Badge color="green" size="sm">Cash</Badge> : '-'}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}

      {/* Mortgage History */}
      {property.mortgages && property.mortgages.length > 0 && (
        <Card>
          <h2 className="text-lg font-semibold mb-4">Mortgage History</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full divide-y divide-gray-200">
              <thead className="bg-gray-50">
                <tr>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Date</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Original Amount</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Est. Balance</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Lender</th>
                  <th className="px-4 py-3 text-left text-xs font-semibold text-gray-600">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-gray-200">
                {property.mortgages.map((m) => (
                  <tr key={m.id}>
                    <td className="px-4 py-3 text-sm">{formatDate(m.recording_date)}</td>
                    <td className="px-4 py-3 text-sm font-medium">{formatCurrency(m.original_amount)}</td>
                    <td className="px-4 py-3 text-sm">{formatCurrency(m.estimated_remaining_balance)}</td>
                    <td className="px-4 py-3 text-sm">{m.lender_name || '-'}</td>
                    <td className="px-4 py-3 text-sm">
                      {m.is_released ? (
                        <Badge color="gray" size="sm">Released</Badge>
                      ) : (
                        <Badge color="blue" size="sm">Active</Badge>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </Card>
      )}
    </div>
  )
}
