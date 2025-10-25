import React, { createContext, useContext, useState, useEffect } from 'react'
import { message } from 'antd'
import api from './api'

const AuthContext = createContext()

export function useAuth() {
  return useContext(AuthContext)
}

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    const token = localStorage.getItem('token')
    if (token) {
      api.defaults.headers.common['Authorization'] = `Bearer ${token}`
      fetchUser()
    } else {
      setLoading(false)
    }
  }, [])

  const fetchUser = async () => {
    try {
      const response = await api.get('/auth/me')
      setUser(response.data)
    } catch (error) {
      console.log('Token验证失败，清除本地存储')
      localStorage.removeItem('token')
      delete api.defaults.headers.common['Authorization']
      setUser(null)
    } finally {
      setLoading(false)
    }
  }

  const login = async (username, password) => {
    try {
      console.log('开始登录:', username)
      const formData = new URLSearchParams()
      formData.append('username', username)
      formData.append('password', password)
      
      console.log('发送登录请求到:', '/auth/login')
      const response = await api.post('/auth/login', formData, {
        headers: {
          'Content-Type': 'application/x-www-form-urlencoded',
        },
      })
      
      console.log('登录响应:', response.data)
      const { access_token } = response.data
      localStorage.setItem('token', access_token)
      api.defaults.headers.common['Authorization'] = `Bearer ${access_token}`
      
      await fetchUser()
      message.success('登录成功')
      return true
    } catch (error) {
      console.error('登录错误:', error)
      console.error('错误响应:', error.response?.data)
      message.error('登录失败: ' + (error.response?.data?.detail || error.message))
      return false
    }
  }

  const register = async (username, email, password) => {
    try {
      await api.post('/auth/register', {
        username,
        email,
        password
      })
      message.success('注册成功，请登录')
      return true
    } catch (error) {
      message.error('注册失败: ' + (error.response?.data?.detail || error.message))
      return false
    }
  }

  const logout = () => {
    localStorage.removeItem('token')
    delete api.defaults.headers.common['Authorization']
    setUser(null)
    message.success('已退出登录')
  }

  const value = {
    user,
    loading,
    login,
    register,
    logout
  }

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  )
}
