import { useState } from 'react'
import Card from '../common/Card'
import Button from '../common/Button'
import Input from '../common/Input'
import type { PropertyFilters } from '../../types'

interface PropertyFiltersPanelProps {
  filters: PropertyFilters
  filterOptions?: {
    zip_codes: string[]
    cities: string[]
    neighborhoods: string[]
  }
  onFiltersChange: (filters: Partial<PropertyFilters>) => void
}

export default function PropertyFiltersPanel({
  filters,
  filterOptions,
  onFiltersChange,
}: PropertyFiltersPanelProps) {
  const [localFilters, setLocalFilters] = useState(filters)

  const handleQuickFilter = (key: keyof PropertyFilters, value: boolean | undefined) => {
    onFiltersChange({ [key]: value })
  }

  const handleRangeChange = (key: string, value: string) => {
    setLocalFilters(prev => ({
      ...prev,
      [key]: value ? parseInt(value) : undefined,
    }))
  }

  const applyRangeFilters = () => {
    onFiltersChange(localFilters)
  }

  const clearFilters = () => {
    onFiltersChange({
      is_absentee: undefined,
      is_high_equity: undefined,
      is_free_and_clear: undefined,
      is_tax_delinquent: undefined,
      is_out_of_state_absentee: undefined,
      is_tired_landlord: undefined,
      is_corporate_owned: undefined,
      is_trust_owned: undefined,
      min_estimated_value: undefined,
      max_estimated_value: undefined,
      min_equity_percent: undefined,
      max_equity_percent: undefined,
      min_bedrooms: undefined,
      max_bedrooms: undefined,
      min_sqft: undefined,
      max_sqft: undefined,
      min_year_built: undefined,
      max_year_built: undefined,
      min_years_owned: undefined,
      zip_codes: undefined,
      search: undefined,
    })
  }

  const quickFilters = [
    { key: 'is_absentee', label: 'Absentee Owner', value: filters.is_absentee },
    { key: 'is_out_of_state_absentee', label: 'Out of State', value: filters.is_out_of_state_absentee },
    { key: 'is_high_equity', label: 'High Equity (40%+)', value: filters.is_high_equity },
    { key: 'is_free_and_clear', label: 'Free & Clear', value: filters.is_free_and_clear },
    { key: 'is_tax_delinquent', label: 'Tax Delinquent', value: filters.is_tax_delinquent },
    { key: 'has_code_violations', label: 'Code Violations', value: filters.has_code_violations },
    { key: 'is_tired_landlord', label: 'Tired Landlord', value: filters.is_tired_landlord },
    { key: 'is_corporate_owned', label: 'Corporate Owned', value: filters.is_corporate_owned },
    { key: 'is_trust_owned', label: 'Trust Owned', value: filters.is_trust_owned },
    { key: 'is_individual_owner', label: 'Individual Owner', value: filters.is_individual_owner },
  ]

  return (
    <Card className="sticky top-4">
      <div className="flex items-center justify-between mb-4">
        <h3 className="font-semibold text-gray-900">Filters</h3>
        <Button variant="ghost" size="sm" onClick={clearFilters}>
          Clear All
        </Button>
      </div>

      {/* Quick Filters */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-700 mb-3">Quick Filters</h4>
        <div className="space-y-2">
          {quickFilters.map((filter) => (
            <label key={filter.key} className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                checked={filter.value === true}
                onChange={(e) => handleQuickFilter(
                  filter.key as keyof PropertyFilters,
                  e.target.checked ? true : undefined
                )}
              />
              <span className="text-sm text-gray-600">{filter.label}</span>
            </label>
          ))}
        </div>
      </div>

      {/* Value Range */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-700 mb-3">Estimated Value</h4>
        <div className="grid grid-cols-2 gap-2">
          <Input
            placeholder="Min"
            type="number"
            value={localFilters.min_estimated_value ? localFilters.min_estimated_value / 100 : ''}
            onChange={(e) => handleRangeChange('min_estimated_value', e.target.value ? String(parseInt(e.target.value) * 100) : '')}
          />
          <Input
            placeholder="Max"
            type="number"
            value={localFilters.max_estimated_value ? localFilters.max_estimated_value / 100 : ''}
            onChange={(e) => handleRangeChange('max_estimated_value', e.target.value ? String(parseInt(e.target.value) * 100) : '')}
          />
        </div>
      </div>

      {/* Equity Percent */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-700 mb-3">Equity %</h4>
        <div className="grid grid-cols-2 gap-2">
          <Input
            placeholder="Min %"
            type="number"
            value={localFilters.min_equity_percent || ''}
            onChange={(e) => handleRangeChange('min_equity_percent', e.target.value)}
          />
          <Input
            placeholder="Max %"
            type="number"
            value={localFilters.max_equity_percent || ''}
            onChange={(e) => handleRangeChange('max_equity_percent', e.target.value)}
          />
        </div>
      </div>

      {/* Bedrooms */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-700 mb-3">Bedrooms</h4>
        <div className="grid grid-cols-2 gap-2">
          <Input
            placeholder="Min"
            type="number"
            value={localFilters.min_bedrooms || ''}
            onChange={(e) => handleRangeChange('min_bedrooms', e.target.value)}
          />
          <Input
            placeholder="Max"
            type="number"
            value={localFilters.max_bedrooms || ''}
            onChange={(e) => handleRangeChange('max_bedrooms', e.target.value)}
          />
        </div>
      </div>

      {/* Sqft */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-700 mb-3">Square Feet</h4>
        <div className="grid grid-cols-2 gap-2">
          <Input
            placeholder="Min"
            type="number"
            value={localFilters.min_sqft || ''}
            onChange={(e) => handleRangeChange('min_sqft', e.target.value)}
          />
          <Input
            placeholder="Max"
            type="number"
            value={localFilters.max_sqft || ''}
            onChange={(e) => handleRangeChange('max_sqft', e.target.value)}
          />
        </div>
      </div>

      {/* Year Built */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-700 mb-3">Year Built</h4>
        <div className="grid grid-cols-2 gap-2">
          <Input
            placeholder="Min"
            type="number"
            value={localFilters.min_year_built || ''}
            onChange={(e) => handleRangeChange('min_year_built', e.target.value)}
          />
          <Input
            placeholder="Max"
            type="number"
            value={localFilters.max_year_built || ''}
            onChange={(e) => handleRangeChange('max_year_built', e.target.value)}
          />
        </div>
      </div>

      {/* Years Owned */}
      <div className="mb-6">
        <h4 className="text-sm font-medium text-gray-700 mb-3">Years Owned</h4>
        <div className="grid grid-cols-2 gap-2">
          <Input
            placeholder="Min"
            type="number"
            value={localFilters.min_years_owned || ''}
            onChange={(e) => handleRangeChange('min_years_owned', e.target.value)}
          />
          <Input
            placeholder="Max"
            type="number"
            value={localFilters.max_years_owned || ''}
            onChange={(e) => handleRangeChange('max_years_owned', e.target.value)}
          />
        </div>
      </div>

      {/* Zip Codes */}
      {filterOptions?.zip_codes && filterOptions.zip_codes.length > 0 && (
        <div className="mb-6">
          <h4 className="text-sm font-medium text-gray-700 mb-3">Zip Codes</h4>
          <div className="max-h-40 overflow-y-auto space-y-1">
            {filterOptions.zip_codes.slice(0, 20).map((zip) => (
              <label key={zip} className="flex items-center gap-2 cursor-pointer">
                <input
                  type="checkbox"
                  className="h-4 w-4 rounded border-gray-300 text-primary-600 focus:ring-primary-500"
                  checked={filters.zip_codes?.includes(zip) || false}
                  onChange={(e) => {
                    const currentZips = filters.zip_codes || []
                    const newZips = e.target.checked
                      ? [...currentZips, zip]
                      : currentZips.filter(z => z !== zip)
                    onFiltersChange({ zip_codes: newZips.length > 0 ? newZips : undefined })
                  }}
                />
                <span className="text-sm text-gray-600">{zip}</span>
              </label>
            ))}
          </div>
        </div>
      )}

      <Button className="w-full" onClick={applyRangeFilters}>
        Apply Filters
      </Button>
    </Card>
  )
}
