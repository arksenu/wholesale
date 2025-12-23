import { useState } from 'react'
import Card, { CardHeader } from '../components/common/Card'
import Button from '../components/common/Button'
import Input from '../components/common/Input'

export default function Settings() {
  const [activeTab, setActiveTab] = useState('general')

  const tabs = [
    { id: 'general', label: 'General' },
    { id: 'data', label: 'Data Sources' },
    { id: 'templates', label: 'Templates' },
    { id: 'integrations', label: 'Integrations' },
  ]

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-500 mt-1">Configure your CRM settings</p>
      </div>

      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="-mb-px flex gap-6">
          {tabs.map((tab) => (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id)}
              className={`py-4 px-1 border-b-2 font-medium text-sm ${
                activeTab === tab.id
                  ? 'border-primary-500 text-primary-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              {tab.label}
            </button>
          ))}
        </nav>
      </div>

      {/* Tab Content */}
      {activeTab === 'general' && (
        <div className="space-y-6">
          <Card>
            <CardHeader 
              title="Market Settings" 
              description="Configure your primary market" 
            />
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input label="County" defaultValue="Marion" />
              <Input label="State" defaultValue="IN" />
              <Input label="Primary City" defaultValue="Indianapolis" />
            </div>
          </Card>

          <Card>
            <CardHeader 
              title="Default Values" 
              description="Default calculation parameters" 
            />
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <Input 
                label="Default Interest Rate (%)" 
                type="number" 
                defaultValue="6.5" 
              />
              <Input 
                label="Default Loan Term (years)" 
                type="number" 
                defaultValue="30" 
              />
              <Input 
                label="High Equity Threshold (%)" 
                type="number" 
                defaultValue="40" 
              />
              <Input 
                label="Tired Landlord Min Years" 
                type="number" 
                defaultValue="5" 
              />
            </div>
          </Card>
        </div>
      )}

      {activeTab === 'data' && (
        <div className="space-y-6">
          <Card>
            <CardHeader 
              title="Marion County Data Sources" 
              description="Public data sources for Indianapolis/Marion County" 
            />
            <div className="space-y-4">
              <div className="p-4 border rounded-lg">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">Assessor Data</h4>
                    <p className="text-sm text-gray-500">
                      Property characteristics, values, and owner information
                    </p>
                    <a 
                      href="https://www.indy.gov/activity/property-assessment-data" 
                      target="_blank"
                      className="text-sm text-primary-600 hover:underline"
                    >
                      https://www.indy.gov/activity/property-assessment-data
                    </a>
                  </div>
                  <Button variant="outline" size="sm">Configure</Button>
                </div>
              </div>

              <div className="p-4 border rounded-lg">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">Recorder Data</h4>
                    <p className="text-sm text-gray-500">
                      Deed transfers, mortgage recordings, liens
                    </p>
                    <a 
                      href="https://www.indy.gov/agency/county-recorder" 
                      target="_blank"
                      className="text-sm text-primary-600 hover:underline"
                    >
                      https://www.indy.gov/agency/county-recorder
                    </a>
                  </div>
                  <Button variant="outline" size="sm">Configure</Button>
                </div>
              </div>

              <div className="p-4 border rounded-lg">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">Code Violations</h4>
                    <p className="text-sm text-gray-500">
                      Building and neighborhood services violations
                    </p>
                  </div>
                  <Button variant="outline" size="sm">Configure</Button>
                </div>
              </div>
            </div>
          </Card>

          <Card>
            <CardHeader 
              title="Scheduled Imports" 
              description="Automatic data refresh schedule" 
            />
            <p className="text-gray-500 text-sm">
              Coming soon: Schedule automatic re-imports of data sources
            </p>
          </Card>
        </div>
      )}

      {activeTab === 'templates' && (
        <div className="space-y-6">
          <Card>
            <CardHeader 
              title="SMS Templates" 
              description="Quick message templates for outreach" 
            />
            <div className="space-y-4">
              <div className="p-4 border rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium">Initial Outreach</h4>
                  <Button variant="ghost" size="sm">Edit</Button>
                </div>
                <p className="text-sm text-gray-600">
                  Hi {'{{first_name}}'}, I noticed you own a property at {'{{property_address}}'} in {'{{city}}'}. 
                  I'm a local investor and would love to chat if you're interested in selling. 
                  Would you be open to a quick call?
                </p>
              </div>

              <div className="p-4 border rounded-lg">
                <div className="flex items-center justify-between mb-2">
                  <h4 className="font-medium">Follow Up</h4>
                  <Button variant="ghost" size="sm">Edit</Button>
                </div>
                <p className="text-sm text-gray-600">
                  Hi {'{{first_name}}'}, just following up on my earlier message about your property at {'{{property_address}}'}. 
                  Still interested in chatting if the timing works for you!
                </p>
              </div>

              <Button variant="outline">
                Add Template
              </Button>
            </div>
          </Card>

          <Card>
            <CardHeader 
              title="Call Scripts" 
              description="Scripts for phone calls" 
            />
            <p className="text-gray-500 text-sm">
              Configure call scripts for your outreach team
            </p>
          </Card>
        </div>
      )}

      {activeTab === 'integrations' && (
        <div className="space-y-6">
          <Card>
            <CardHeader 
              title="Skip Tracing" 
              description="Connect skip tracing services" 
            />
            <div className="space-y-4">
              <div className="p-4 border rounded-lg">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">Manual Entry</h4>
                    <p className="text-sm text-gray-500">Currently active - enter data manually</p>
                  </div>
                  <span className="px-2 py-1 bg-green-100 text-green-700 text-xs rounded">Active</span>
                </div>
              </div>

              <div className="p-4 border rounded-lg opacity-50">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">SkipGenie API</h4>
                    <p className="text-sm text-gray-500">Coming soon</p>
                  </div>
                  <Button variant="outline" size="sm" disabled>Connect</Button>
                </div>
              </div>

              <div className="p-4 border rounded-lg opacity-50">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">REISkip API</h4>
                    <p className="text-sm text-gray-500">Coming soon</p>
                  </div>
                  <Button variant="outline" size="sm" disabled>Connect</Button>
                </div>
              </div>
            </div>
          </Card>

          <Card>
            <CardHeader 
              title="Communication" 
              description="Connect calling and SMS services" 
            />
            <div className="space-y-4">
              <div className="p-4 border rounded-lg opacity-50">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-medium">Twilio</h4>
                    <p className="text-sm text-gray-500">SMS and calling</p>
                  </div>
                  <Button variant="outline" size="sm" disabled>Connect</Button>
                </div>
              </div>
            </div>
          </Card>
        </div>
      )}
    </div>
  )
}
