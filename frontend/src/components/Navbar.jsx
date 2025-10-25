import React from 'react'
import { Layout, Menu, Button, Avatar, Dropdown } from 'antd'
import { 
  HomeOutlined, 
  HeartOutlined, 
  MedicineBoxOutlined, 
  CameraOutlined,
  UserOutlined,
  LogoutOutlined
} from '@ant-design/icons'
import { useNavigate, useLocation } from 'react-router-dom'
import { useAuth } from '../services/AuthContext'

const { Header } = Layout

function Navbar() {
  const navigate = useNavigate()
  const location = useLocation()
  const { user, logout } = useAuth()

  const menuItems = [
    {
      key: '/',
      icon: <HomeOutlined />,
      label: '首页',
    },
    {
      key: '/health',
      icon: <HeartOutlined />,
      label: '健康数据',
    },
    {
      key: '/medications',
      icon: <MedicineBoxOutlined />,
      label: '用药管理',
    },
    {
      key: '/ocr',
      icon: <CameraOutlined />,
      label: '智能识别',
    },
  ]

  const userMenuItems = [
    {
      key: 'profile',
      icon: <UserOutlined />,
      label: '个人资料',
    },
    {
      key: 'logout',
      icon: <LogoutOutlined />,
      label: '退出登录',
      onClick: logout,
    },
  ]

  return (
    <Header style={{ 
      display: 'flex', 
      alignItems: 'center', 
      justifyContent: 'space-between',
      background: 'white',
      boxShadow: '0 2px 8px rgba(0,0,0,0.1)',
      padding: '0 20px'
    }}>
      <div style={{ display: 'flex', alignItems: 'center' }}>
        <h2 style={{ margin: 0, color: '#1890ff', marginRight: '40px' }}>
          AI医疗健康助手
        </h2>
        <Menu
          mode="horizontal"
          selectedKeys={[location.pathname]}
          items={menuItems}
          onClick={({ key }) => navigate(key)}
          style={{ border: 'none', background: 'transparent' }}
        />
      </div>
      
      <Dropdown
        menu={{ items: userMenuItems }}
        placement="bottomRight"
        arrow
      >
        <Button type="text" style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
          <Avatar icon={<UserOutlined />} />
          {user?.username}
        </Button>
      </Dropdown>
    </Header>
  )
}

export default Navbar
