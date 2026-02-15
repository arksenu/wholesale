import { Routes, Route } from 'react-router-dom'
import Layout from './components/common/Layout'
import Dashboard from './pages/Dashboard'
import Properties from './pages/Properties'
import PropertyDetail from './pages/PropertyDetail'
import SellerLeads from './pages/SellerLeads'
import BuyerLeads from './pages/BuyerLeads'
import LeadDetail from './pages/LeadDetail'
import Deals from './pages/Deals'
import Lists from './pages/Lists'
import Settings from './pages/Settings'
import Import from './pages/Import'

function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Dashboard />} />
        <Route path="properties" element={<Properties />} />
        <Route path="properties/:id" element={<PropertyDetail />} />
        <Route path="leads/sellers" element={<SellerLeads />} />
        <Route path="leads/buyers" element={<BuyerLeads />} />
        <Route path="leads/:id" element={<LeadDetail />} />
        <Route path="deals" element={<Deals />} />
        <Route path="lists" element={<Lists />} />
        <Route path="settings" element={<Settings />} />
        <Route path="import" element={<Import />} />
      </Route>
    </Routes>
  )
}

export default App
