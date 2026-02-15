import { useState, useCallback } from 'react'
import { useDropzone } from 'react-dropzone'
import { useMutation } from '@tanstack/react-query'
import { 
  CloudArrowUpIcon, 
  DocumentIcon,
  CheckCircleIcon,
  XCircleIcon,
  ArrowRightIcon,
} from '@heroicons/react/24/outline'
import Card from '../components/common/Card'
import Button from '../components/common/Button'
import Select from '../components/common/Select'
import { importApi } from '../services/api'
import toast from 'react-hot-toast'

interface ColumnMapping {
  source: string
  target: string
}

const TARGET_FIELDS = [
  { value: '', label: 'Skip this column' },
  
  // === PROPERTY IDENTIFIERS ===
  { value: 'parcel_id', label: '📍 Parcel ID / APN' },
  { value: 'address', label: '📍 Full Property Address' },
  { value: 'street_number', label: '📍 Street Number (e.g. 2125)' },
  { value: 'street_direction', label: '📍 Street Direction (e.g. N, S, E, W)' },
  { value: 'street_name', label: '📍 Street Name (e.g. PENNSYLVANIA)' },
  { value: 'street_suffix', label: '📍 Street Suffix (e.g. ST, AVE)' },
  { value: 'city', label: '📍 City' },
  { value: 'zip_code', label: '📍 Zip Code' },
  { value: 'county', label: '📍 County' },
  
  // === OWNER INFO ===
  { value: 'owner_name', label: '👤 Owner Name (Full)' },
  { value: 'owner_first_name', label: '👤 Owner First Name' },
  { value: 'mailing_address', label: '👤 Mailing Address' },
  { value: 'mailing_city', label: '👤 Mailing City' },
  { value: 'mailing_state', label: '👤 Mailing State' },
  { value: 'mailing_zip', label: '👤 Mailing Zip' },
  
  // === PROPERTY CHARACTERISTICS ===
  { value: 'property_type', label: '🏠 Property Type' },
  { value: 'property_type_detail', label: '🏠 Property Type (Detailed)' },
  { value: 'bedrooms', label: '🏠 Bedrooms' },
  { value: 'bathrooms', label: '🏠 Bathrooms' },
  { value: 'sqft', label: '🏠 Building Sqft' },
  { value: 'lot_size_sqft', label: '🏠 Lot Size (sqft)' },
  { value: 'lot_size_acres', label: '🏠 Lot Size (acres)' },
  { value: 'year_built', label: '🏠 Year Built' },
  { value: 'stories', label: '🏠 Stories' },
  { value: 'unit_count', label: '🏠 Unit Count' },
  
  // === VALUATION ===
  { value: 'assessed_value', label: '💰 Total Assessed Value' },
  { value: 'land_value', label: '💰 Land Value' },
  { value: 'improvement_value', label: '💰 Improvement Value' },
  { value: 'estimated_market_value', label: '💰 Estimated Market Value' },
  
  // === INVESTMENT ANALYSIS ===
  { value: 'arv', label: '📊 ARV (After Repair Value)' },
  { value: 'arv_percentage', label: '📊 % of ARV' },
  { value: 'spread', label: '📊 Spread' },
  
  // === EQUITY & LOANS ===
  { value: 'estimated_equity', label: '💵 Estimated Equity' },
  { value: 'equity_percentage', label: '💵 Equity %' },
  { value: 'total_loan_balance', label: '💵 Total Loan Balance' },
  { value: 'ltv_percentage', label: '💵 LTV (Loan to Value) %' },
  
  // === SALE HISTORY ===
  { value: 'last_sale_date', label: '📅 Last Sale Date' },
  { value: 'last_sale_price', label: '📅 Last Sale Price' },
  
  // === STATUS FLAGS ===
  { value: 'is_vacant', label: '🚩 Is Vacant' },
  { value: 'is_owner_occupied', label: '🚩 Owner Occupied' },
  { value: 'is_tax_delinquent', label: '🚩 Tax Delinquent' },
  { value: 'has_code_violations', label: '🚩 Code Violations' },
  
  // === FORECLOSURE ===
  { value: 'is_in_foreclosure', label: '⚠️ In Foreclosure' },
  { value: 'foreclosure_status', label: '⚠️ Foreclosure Status' },
  { value: 'foreclosure_auction_date', label: '⚠️ Foreclosure Auction Date' },
  { value: 'foreclosure_recording_date', label: '⚠️ Foreclosure Recording Date' },
  { value: 'foreclosure_document_type', label: '⚠️ Foreclosure Document Type' },
  
  // === MLS / LISTING ===
  { value: 'is_listed', label: '🏷️ Is Listed (MLS)' },
  { value: 'mls_status', label: '🏷️ MLS Status' },
  { value: 'mls_listing_date', label: '🏷️ MLS Listing Date' },
  { value: 'mls_listing_price', label: '🏷️ MLS Listing Price' },
  { value: 'mls_days_on_market', label: '🏷️ Days on Market' },
  
  // === CONTACT INFO (OWNER) ===
  { value: 'phone_1', label: '📞 Phone 1' },
  { value: 'phone_1_type', label: '📞 Phone 1 Type' },
  { value: 'phone_1_dnc', label: '📞 Phone 1 DNC' },
  { value: 'phone_2', label: '📞 Phone 2' },
  { value: 'phone_2_type', label: '📞 Phone 2 Type' },
  { value: 'phone_2_dnc', label: '📞 Phone 2 DNC' },
  { value: 'phone_3', label: '📞 Phone 3' },
  { value: 'phone_4', label: '📞 Phone 4' },
  { value: 'phone_5', label: '📞 Phone 5' },
  { value: 'email', label: '📧 Email' },
  { value: 'email_2', label: '📧 Email 2' },
  
  // === OWNER FLAGS ===
  { value: 'is_litigator', label: '⚖️ Is Litigator' },
  { value: 'contact_obtained', label: '✓ Contact Obtained' },
  
  // === TAGS / LISTS ===
  { value: 'list_source', label: '📋 List / Source' },
  { value: 'tags', label: '🏷️ Tags' },
]

export default function Import() {
  const [step, setStep] = useState<'upload' | 'mapping' | 'importing' | 'complete'>('upload')
  const [fileInfo, setFileInfo] = useState<{ file_id: string; filename: string } | null>(null)
  const [preview, setPreview] = useState<{
    columns: string[]
    sample_data: Record<string, unknown>[]
    detected_mappings: Record<string, string>
    total_rows: number
  } | null>(null)
  const [mappings, setMappings] = useState<ColumnMapping[]>([])
  const [importResult, setImportResult] = useState<{
    imported: number
    updated: number
    skipped: number
    errors: Array<{ row: number; error: string }>
  } | null>(null)

  const uploadMutation = useMutation({
    mutationFn: (file: File) => importApi.upload(file),
    onSuccess: async (data) => {
      toast.dismiss('upload')
      setFileInfo(data)
      
      // Get preview
      try {
        toast.loading('Loading preview...', { id: 'preview' })
        const previewData = await importApi.preview(data.file_id)
        toast.dismiss('preview')
        setPreview(previewData)
        
        // Initialize mappings with detected mappings
        const initialMappings = previewData.columns.map((col: string) => ({
          source: col,
          target: previewData.detected_mappings[col] || '',
        }))
        setMappings(initialMappings)
        
        setStep('mapping')
        toast.success('File uploaded successfully')
      } catch (previewError: any) {
        toast.dismiss('preview')
        console.error('Preview error:', previewError)
        toast.error(`Upload succeeded but preview failed: ${previewError?.response?.data?.detail || previewError?.message || 'Unknown error'}`)
      }
    },
    onError: (error: any) => {
      toast.dismiss('upload')
      console.error('Upload error:', error)
      const message = error?.response?.data?.detail || error?.message || 'Failed to upload file'
      toast.error(message)
    },
  })

  const importMutation = useMutation({
    mutationFn: () => {
      if (!fileInfo) throw new Error('No file uploaded')
      const validMappings = mappings.filter(m => m.target)
      console.log('Calling importProperties with:', fileInfo.file_id, validMappings)
      return importApi.importProperties(fileInfo.file_id, validMappings)
    },
    onSuccess: (data) => {
      console.log('Import success:', data)
      setImportResult(data)
      setStep('complete')
      toast.success(`Imported ${data.imported} properties`)
    },
    onError: (error: any) => {
      console.error('Import error:', error)
      toast.error(`Import failed: ${error?.message || 'Unknown error'}`)
    },
  })

  const onDrop = useCallback((acceptedFiles: File[], rejectedFiles: any[]) => {
    console.log('onDrop called', { acceptedFiles, rejectedFiles })
    if (rejectedFiles.length > 0) {
      const rejection = rejectedFiles[0]
      console.log('File rejected:', rejection)
      const errors = rejection.errors.map((e: any) => e.message).join(', ')
      toast.error(`File rejected: ${errors}`)
      return
    }
    if (acceptedFiles.length > 0) {
      const file = acceptedFiles[0]
      console.log('Starting upload for file:', file.name, 'Size:', file.size, 'Type:', file.type)
      
      // Verify file is readable
      try {
        console.log('File object valid:', !!file, 'Size > 0:', file.size > 0)
        toast.loading('Uploading file...', { id: 'upload' })
        uploadMutation.mutate(file)
      } catch (err) {
        console.error('Error preparing file:', err)
        toast.error('Error preparing file for upload')
      }
    }
  }, [uploadMutation])

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
    },
    maxFiles: 1,
    maxSize: 200 * 1024 * 1024, // 200MB
    onDropRejected: (rejectedFiles) => {
      rejectedFiles.forEach((file) => {
        file.errors.forEach((err: any) => {
          if (err.code === 'file-too-large') {
            toast.error(`File is too large. Maximum size is 200MB`)
          } else if (err.code === 'file-invalid-type') {
            toast.error(`Invalid file type. Please upload CSV, XLS, or XLSX`)
          } else {
            toast.error(err.message)
          }
        })
      })
    },
  })

  const updateMapping = (index: number, target: string) => {
    const newMappings = [...mappings]
    newMappings[index].target = target
    setMappings(newMappings)
  }

  const startImport = () => {
    setStep('importing')
    importMutation.mutate()
  }

  const reset = () => {
    setStep('upload')
    setFileInfo(null)
    setPreview(null)
    setMappings([])
    setImportResult(null)
  }

  return (
    <div className="max-w-4xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Import Data</h1>
        <p className="text-gray-500 mt-1">
          Import property data from CSV or Excel files
        </p>
      </div>

      {/* Progress Steps */}
      <div className="flex items-center gap-4">
        {['Upload', 'Map Columns', 'Import', 'Complete'].map((label, idx) => {
          const stepNum = idx + 1
          const isActive = 
            (step === 'upload' && stepNum === 1) ||
            (step === 'mapping' && stepNum === 2) ||
            (step === 'importing' && stepNum === 3) ||
            (step === 'complete' && stepNum === 4)
          const isComplete = 
            (step === 'mapping' && stepNum === 1) ||
            (step === 'importing' && stepNum <= 2) ||
            (step === 'complete' && stepNum <= 3)
          
          return (
            <div key={label} className="flex items-center gap-2">
              <div className={`h-8 w-8 rounded-full flex items-center justify-center text-sm font-medium ${
                isComplete ? 'bg-green-500 text-white' :
                isActive ? 'bg-primary-600 text-white' :
                'bg-gray-200 text-gray-500'
              }`}>
                {isComplete ? <CheckCircleIcon className="h-5 w-5" /> : stepNum}
              </div>
              <span className={isActive ? 'font-medium' : 'text-gray-500'}>{label}</span>
              {idx < 3 && <ArrowRightIcon className="h-4 w-4 text-gray-300" />}
            </div>
          )
        })}
      </div>

      {/* Step Content */}
      {step === 'upload' && (
        <Card>
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
              isDragActive ? 'border-primary-500 bg-primary-50' : 'border-gray-300 hover:border-gray-400'
            }`}
          >
            <input {...getInputProps()} />
            <CloudArrowUpIcon className="h-12 w-12 text-gray-400 mx-auto mb-4" />
            {isDragActive ? (
              <p className="text-primary-600 font-medium">Drop the file here...</p>
            ) : (
              <>
                <p className="text-gray-600 font-medium mb-2">
                  Drag and drop a file here, or click to select
                </p>
                <p className="text-sm text-gray-400">
                  Supports CSV, XLS, and XLSX files up to 200MB
                </p>
              </>
            )}
          </div>

          <div className="mt-6">
            <h3 className="font-medium mb-2">Supported Data Sources</h3>
            <ul className="text-sm text-gray-600 space-y-1">
              <li>• <strong>BatchLeads</strong> - Full export with skip trace data</li>
              <li>• <strong>PropStream</strong> - Property lists and lead exports</li>
              <li>• <strong>DataTree / PropertyRadar</strong> - County record exports</li>
              <li>• <strong>County Assessor</strong> - Bulk data exports</li>
              <li>• <strong>Tax Delinquent Lists</strong> - County treasurer data</li>
              <li>• <strong>Code Violation Lists</strong> - City enforcement data</li>
              <li>• Custom spreadsheets with property data</li>
            </ul>
            <p className="text-xs text-gray-400 mt-2">
              Unmapped columns will be stored in additional data for future use.
            </p>
          </div>
        </Card>
      )}

      {step === 'mapping' && preview && (
        <div className="space-y-6">
          <Card>
            <div className="flex items-center justify-between mb-4">
              <div>
                <h3 className="font-semibold flex items-center gap-2">
                  <DocumentIcon className="h-5 w-5 text-gray-400" />
                  {fileInfo?.filename}
                </h3>
                <p className="text-sm text-gray-500">{preview.total_rows.toLocaleString()} rows</p>
              </div>
              <Button variant="outline" size="sm" onClick={reset}>
                Upload Different File
              </Button>
            </div>
          </Card>

          <Card>
            <h3 className="font-semibold mb-4">Column Mapping</h3>
            <p className="text-sm text-gray-500 mb-6">
              Map your file columns to the corresponding fields. We've auto-detected some mappings.
            </p>

            <div className="space-y-4">
              {mappings.map((mapping, idx) => (
                <div key={mapping.source} className="flex items-center gap-4">
                  <div className="w-1/3">
                    <p className="font-medium text-sm">{mapping.source}</p>
                    <p className="text-xs text-gray-400 truncate">
                      Sample: {String(preview.sample_data[0]?.[mapping.source] || '-')}
                    </p>
                  </div>
                  <ArrowRightIcon className="h-4 w-4 text-gray-300" />
                  <div className="flex-1">
                    <Select
                      value={mapping.target}
                      onChange={(e) => updateMapping(idx, e.target.value)}
                      options={TARGET_FIELDS}
                    />
                  </div>
                </div>
              ))}
            </div>

            <div className="flex justify-end mt-6">
              <Button onClick={startImport} disabled={!mappings.some(m => m.target)}>
                Start Import
              </Button>
            </div>
          </Card>

          {/* Preview Table */}
          <Card>
            <h3 className="font-semibold mb-4">Data Preview</h3>
            <div className="overflow-x-auto">
              <table className="min-w-full text-sm">
                <thead className="bg-gray-50">
                  <tr>
                    {preview.columns.slice(0, 6).map((col) => (
                      <th key={col} className="px-3 py-2 text-left font-medium text-gray-600">
                        {col}
                      </th>
                    ))}
                  </tr>
                </thead>
                <tbody>
                  {preview.sample_data.slice(0, 5).map((row, idx) => (
                    <tr key={idx} className="border-t">
                      {preview.columns.slice(0, 6).map((col) => (
                        <td key={col} className="px-3 py-2 text-gray-900 truncate max-w-[200px]">
                          {String(row[col] || '-')}
                        </td>
                      ))}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </div>
      )}

      {step === 'importing' && (
        <Card className="text-center py-12">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto mb-4"></div>
          <p className="text-lg font-medium">Importing data...</p>
          <p className="text-gray-500">This may take a few minutes for large files.</p>
        </Card>
      )}

      {step === 'complete' && importResult && (
        <Card>
          <div className="text-center py-6">
            <CheckCircleIcon className="h-16 w-16 text-green-500 mx-auto mb-4" />
            <h2 className="text-xl font-bold mb-2">Import Complete!</h2>
          </div>

          <div className="grid grid-cols-3 gap-4 mb-6">
            <div className="text-center p-4 bg-green-50 rounded-lg">
              <p className="text-3xl font-bold text-green-600">{importResult.imported}</p>
              <p className="text-sm text-green-700">Imported</p>
            </div>
            <div className="text-center p-4 bg-blue-50 rounded-lg">
              <p className="text-3xl font-bold text-blue-600">{importResult.updated}</p>
              <p className="text-sm text-blue-700">Updated</p>
            </div>
            <div className="text-center p-4 bg-gray-50 rounded-lg">
              <p className="text-3xl font-bold text-gray-600">{importResult.skipped}</p>
              <p className="text-sm text-gray-700">Skipped</p>
            </div>
          </div>

          {importResult.errors.length > 0 && (
            <div className="mb-6">
              <h3 className="font-medium text-red-600 mb-2 flex items-center gap-2">
                <XCircleIcon className="h-5 w-5" />
                {importResult.errors.length} Errors
              </h3>
              <div className="bg-red-50 rounded-lg p-4 max-h-40 overflow-y-auto">
                {importResult.errors.slice(0, 10).map((err, idx) => (
                  <p key={idx} className="text-sm text-red-700">
                    Row {err.row}: {err.error}
                  </p>
                ))}
                {importResult.errors.length > 10 && (
                  <p className="text-sm text-red-500 mt-2">
                    And {importResult.errors.length - 10} more errors...
                  </p>
                )}
              </div>
            </div>
          )}

          <div className="flex justify-center gap-4">
            <Button variant="outline" onClick={reset}>
              Import More Data
            </Button>
            <Button onClick={() => window.location.href = '/properties'}>
              View Properties
            </Button>
          </div>
        </Card>
      )}
    </div>
  )
}
