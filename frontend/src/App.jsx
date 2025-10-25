import React from 'react'
import { Routes, Route, Navigate } from 'react-router-dom'
import { Layout } from 'antd'
import Navbar from './components/Navbar'
import Login from './pages/Login'
import Register from './pages/Register'
import Dashboard from './pages/Dashboard'
import HealthRecords from './pages/HealthRecords'
import Medications from './pages/Medications'
import OCRUpload from './pages/OCRUpload'
import { AuthProvider, useAuth } from './services/AuthContext'
import './App.css'

const { Content } = Layout

function ProtectedRoute({ children }) {
  const { user, loading } = useAuth()
  
  if (loading) {
    return <div>加载中...</div>
  }
  
  return user ? children : <Navigate to="/login" />
}

function AppContent() {
  const { user } = useAuth()
  
  if (!user) {
    return (
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
    )
  }
  
  return (
    <Layout className="app-container">
      <Navbar />
      <Content className="main-content">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/health" element={<HealthRecords />} />
          <Route path="/medications" element={<Medications />} />
          <Route path="/ocr" element={<OCRUpload />} />
          <Route path="*" element={<Navigate to="/" />} />
        </Routes>
      </Content>
    </Layout>
  )
}

function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  )
}

export default App
