import { useState, useEffect } from 'react'
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { Sidebar } from '@/components/Sidebar'
import { Header } from '@/components/Header'
import { Dashboard } from '@/components/Dashboard'
import { WorkflowManager } from '@/components/WorkflowManager'
import { RuntimeEngines, DataPipeline, Analytics, Settings } from '@/components/PlaceholderComponents'
import './App.css'

function App() {
  const [sidebarOpen, setSidebarOpen] = useState(true)
  const [currentTenant, setCurrentTenant] = useState('demo-tenant')
  const [user, setUser] = useState({
    name: 'Demo User',
    email: 'demo@aicontrolhub.com',
    role: 'admin'
  })

  return (
    <Router>
      <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
        <Sidebar 
          open={sidebarOpen} 
          setOpen={setSidebarOpen}
          currentTenant={currentTenant}
        />
        
        <div className={`transition-all duration-300 ${sidebarOpen ? 'ml-64' : 'ml-16'}`}>
          <Header 
            user={user}
            currentTenant={currentTenant}
            setCurrentTenant={setCurrentTenant}
            sidebarOpen={sidebarOpen}
            setSidebarOpen={setSidebarOpen}
          />
          
          <main className="p-6">
            <Routes>
              <Route path="/" element={<Navigate to="/dashboard" replace />} />
              <Route path="/dashboard" element={<Dashboard currentTenant={currentTenant} />} />
              <Route path="/workflows" element={<WorkflowManager currentTenant={currentTenant} />} />
              <Route path="/engines" element={<RuntimeEngines />} />
              <Route path="/data-pipeline" element={<DataPipeline currentTenant={currentTenant} />} />
              <Route path="/analytics" element={<Analytics currentTenant={currentTenant} />} />
              <Route path="/settings" element={<Settings currentTenant={currentTenant} />} />
            </Routes>
          </main>
        </div>
      </div>
    </Router>
  )
}

export default App
