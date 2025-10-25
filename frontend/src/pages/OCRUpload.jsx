import React, { useState } from 'react'
import { 
  Card, 
  Upload, 
  Button, 
  message, 
  Typography, 
  Tabs, 
  Result, 
  Tag, 
  Spin,
  List,
  Avatar,
  Divider,
  Progress,
  Steps,
  Empty
} from 'antd'
import { 
  CameraOutlined, 
  UploadOutlined, 
  MedicineBoxOutlined,
  AppleOutlined,
  CheckCircleOutlined,
  ExclamationCircleOutlined,
  CloseCircleOutlined
} from '@ant-design/icons'
import api from '../services/api'

const { Title, Paragraph } = Typography
const { Dragger } = Upload

function OCRUpload() {
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [history, setHistory] = useState([])
  const [activeTab, setActiveTab] = useState('upload')
  
  // 进度条相关状态
  const [progress, setProgress] = useState(0)
  const [currentStep, setCurrentStep] = useState(0)
  const [stepStatus, setStepStatus] = useState('process')
  const [progressText, setProgressText] = useState('')

  // 分析步骤定义
  const analysisSteps = [
    { title: '上传图片', description: '正在上传食品图片...' },
    { title: 'OCR识别', description: 'AI正在识别图片中的食品信息...' },
    { title: '获取健康数据', description: '正在获取您的健康记录...' },
    { title: '获取用药信息', description: '正在获取您的用药记录...' },
    { title: '获取药品知识', description: '正在获取药品详细信息...' },
    { title: '智能分析', description: 'AI正在分析食品与您的健康状况...' },
    { title: '生成建议', description: '正在生成个性化健康建议...' },
    { title: '完成分析', description: '分析完成！' }
  ]

  const getSafetyColor = (safety) => {
    switch (safety) {
      case 'safe': return 'success'
      case 'warning': return 'warning'
      case 'danger': return 'error'
      case '适合': return 'success'
      case '谨慎': return 'warning'
      case '不适合': return 'error'
      default: return 'default'
    }
  }

  const getSafetyIcon = (safety) => {
    switch (safety) {
      case 'safe': 
      case '适合': return <CheckCircleOutlined />
      case 'warning': 
      case '谨慎': return <ExclamationCircleOutlined />
      case 'danger': 
      case '不适合': return <CloseCircleOutlined />
      default: return null
    }
  }

  const getSafetyText = (safety) => {
    switch (safety) {
      case 'safe': return '安全'
      case 'warning': return '注意'
      case 'danger': return '危险'
      case '适合': return '适合'
      case '谨慎': return '谨慎'
      case '不适合': return '不适合'
      default: return '未知'
    }
  }

  // 进度条更新函数
  const updateProgress = (step, text, status = 'process') => {
    setCurrentStep(step)
    setProgressText(text)
    setStepStatus(status)
    setProgress((step + 1) * 12.5) // 8个步骤，每个步骤12.5%
  }

  // 模拟进度条更新
  const simulateProgress = () => {
    let step = 0
    const interval = setInterval(() => {
      if (step < analysisSteps.length) {
        updateProgress(step, analysisSteps[step].description)
        step++
      } else {
        clearInterval(interval)
        updateProgress(analysisSteps.length - 1, '分析完成！', 'finish')
      }
    }, 800) // 每800ms更新一次
    
    return interval
  }

  const handleUpload = async (file, type, smart = false) => {
    setLoading(true)
    setResult(null)
    
    // 重置进度条
    setProgress(0)
    setCurrentStep(0)
    setStepStatus('process')
    setProgressText('')
    
    // 开始模拟进度条
    const progressInterval = simulateProgress()
    
    try {
      // 步骤1: 上传图片
      updateProgress(0, '正在上传食品图片...')
      const formData = new FormData()
      formData.append('file', file)
      
      // 步骤2: 开始分析
      updateProgress(1, 'AI正在识别图片中的食品信息...')
      let endpoint
      if (type === 'food') {
        endpoint = smart ? '/ocr/analyze-food-smart' : '/ocr/analyze-food'
      } else {
        endpoint = '/ocr/analyze-medicine'
      }
      
      // 步骤3-6: 模拟后端处理过程
      updateProgress(2, '正在获取您的健康记录...')
      await new Promise(resolve => setTimeout(resolve, 800))
      
      updateProgress(3, '正在获取您的用药记录...')
      await new Promise(resolve => setTimeout(resolve, 800))
      
      updateProgress(4, '正在获取药品详细信息...')
      await new Promise(resolve => setTimeout(resolve, 800))
      
      updateProgress(5, 'AI正在分析食品与您的健康状况...')
      const response = await api.post(endpoint, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      
      // 步骤7: 生成建议
      updateProgress(6, '正在生成个性化健康建议...')
      await new Promise(resolve => setTimeout(resolve, 800))
      
      // 步骤8: 完成
      updateProgress(7, '分析完成！', 'finish')
      setResult({
        ...response.data,
        type: type,
        smart: smart,
        image: URL.createObjectURL(file)
      })
      
      message.success(smart ? '智能分析完成' : '分析完成')
      
      // 刷新历史记录
      if (type === 'food') {
        fetchHistory()
      }
      
    } catch (error) {
      clearInterval(progressInterval)
      setStepStatus('error')
      setProgressText('分析失败')
      message.error('分析失败: ' + (error.response?.data?.detail || error.message))
    } finally {
      setLoading(false)
      clearInterval(progressInterval)
    }
    
    return false // 阻止自动上传
  }

  const fetchHistory = async () => {
    try {
      const response = await api.get('/ocr/food-history')
      setHistory(response.data)
    } catch (error) {
      console.error('获取历史记录失败:', error)
    }
  }

  const uploadProps = (type, smart = false) => ({
    name: 'file',
    multiple: false,
    accept: 'image/*',
    beforeUpload: (file) => {
      handleUpload(file, type, smart)
      return false // 阻止自动上传
    },
    showUploadList: false,
  })

  const tabItems = [
    {
      key: 'upload',
      label: '智能识别',
      children: (
        <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
          <div style={{ marginBottom: '20px', flexShrink: 0 }}>
            <Title level={3}>食品与药品智能识别</Title>
            <Paragraph>
              上传食品或药品图片，AI将为您分析其成分、安全性以及可能的药物相互作用。
            </Paragraph>
          </div>
          
          <div style={{ flex: 1, display: 'flex', flexDirection: 'column', minHeight: 0 }}>
            <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '20px', flex: 1, minHeight: 0 }}>
              {/* 食品识别 */}
              <Card 
                title={
                  <span>
                    <AppleOutlined style={{ marginRight: '8px', color: '#52c41a' }} />
                    食品识别
                  </span>
                }
                hoverable
                style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
                bodyStyle={{ flex: 1, display: 'flex', flexDirection: 'column' }}
              >
                <div style={{ flex: 1, display: 'flex', flexDirection: 'column', justifyContent: 'space-between' }}>
                  <div style={{ marginBottom: '16px' }}>
                    <Upload {...uploadProps('food', true)}>
                      <Button 
                        type="primary" 
                        style={{ width: '100%', marginBottom: '8px', height: '50px', fontSize: '16px' }}
                        disabled={loading}
                      >
                        🧠 智能分析（结合健康状况）
                      </Button>
                    </Upload>
                    <div style={{ textAlign: 'center', fontSize: '12px', color: '#666' }}>
                      基于您的健康数据和用药情况提供个性化建议
                    </div>
                  </div>
                  
                  <Divider>或</Divider>
                  
                  <div style={{ flex: 1, display: 'flex', alignItems: 'center' }}>
                    <Dragger {...uploadProps('food')} style={{ height: '100%', minHeight: '200px' }}>
                      <p className="ant-upload-drag-icon">
                        <CameraOutlined style={{ fontSize: '48px', color: '#52c41a' }} />
                      </p>
                      <p className="ant-upload-text" style={{ fontSize: '16px' }}>基础分析</p>
                      <p className="ant-upload-hint">
                        支持 JPG、PNG 格式，文件大小不超过 10MB
                      </p>
                    </Dragger>
                  </div>
                </div>
              </Card>

              {/* 药品识别 */}
              <Card 
                title={
                  <span>
                    <MedicineBoxOutlined style={{ marginRight: '8px', color: '#1890ff' }} />
                    药品识别
                  </span>
                }
                hoverable
                style={{ height: '100%', display: 'flex', flexDirection: 'column' }}
                bodyStyle={{ flex: 1, display: 'flex', flexDirection: 'column' }}
              >
                <div style={{ flex: 1, display: 'flex', alignItems: 'center' }}>
                  <Dragger {...uploadProps('medicine')} style={{ height: '100%', minHeight: '200px' }}>
                    <p className="ant-upload-drag-icon">
                      <MedicineBoxOutlined style={{ fontSize: '48px', color: '#1890ff' }} />
                    </p>
                    <p className="ant-upload-text" style={{ fontSize: '16px' }}>点击或拖拽上传药品图片</p>
                    <p className="ant-upload-hint">
                      支持 JPG、PNG 格式，文件大小不超过 10MB
                    </p>
                  </Dragger>
                </div>
              </Card>
            </div>

            {/* 分析结果 */}
            {loading && (
              <Card style={{ marginTop: '20px', textAlign: 'center', flexShrink: 0 }}>
                <div style={{ marginBottom: '24px' }}>
                  <Title level={4}>AI正在分析中...</Title>
                  <Paragraph>请稍候，这可能需要30-60秒</Paragraph>
                </div>
                
                {/* 进度条 */}
                <div style={{ marginBottom: '24px' }}>
                  <Progress 
                    percent={progress} 
                    status={stepStatus}
                    strokeColor={{
                      '0%': '#108ee9',
                      '100%': '#87d068',
                    }}
                    style={{ marginBottom: '16px' }}
                  />
                  <div style={{ fontSize: '16px', fontWeight: 'bold', color: '#1890ff' }}>
                    {progressText}
                  </div>
                </div>
                
                {/* 步骤指示器 */}
                <Steps
                  current={currentStep}
                  status={stepStatus}
                  size="small"
                  direction="horizontal"
                  style={{ marginTop: '20px' }}
                >
                  {analysisSteps.map((step, index) => (
                    <Steps.Step 
                      key={index} 
                      title={step.title}
                      description={index === currentStep ? step.description : ''}
                    />
                  ))}
                </Steps>
              </Card>
            )}

            {result && (
              <Card 
                title={
                  <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                    <span>{result.type === 'food' ? '食品分析' : '药品分析'}</span>
                    {result.smart && <Tag color="blue">智能分析</Tag>}
                  </div>
                }
                style={{ marginTop: '20px', flexShrink: 0 }}
                extra={
                  <Tag 
                    color={getSafetyColor(result.analysis?.is_safe || result.smart_analysis?.overall_recommendation)} 
                    icon={getSafetyIcon(result.analysis?.is_safe || result.smart_analysis?.overall_recommendation)}
                  >
                    {getSafetyText(result.analysis?.is_safe || result.smart_analysis?.overall_recommendation)}
                  </Tag>
                }
              >
                <div style={{ display: 'flex', gap: '20px' }}>
                  <div style={{ flex: '0 0 200px' }}>
                    <img 
                      src={result.image} 
                      alt="上传的图片" 
                      style={{ 
                        width: '100%', 
                        height: '200px', 
                        objectFit: 'cover',
                        borderRadius: '8px'
                      }} 
                    />
                  </div>
                  <div style={{ flex: 1 }}>
                    {result.smart ? (
                      <div>
                        {/* 第一步：OCR识别结果 */}
                        <div style={{ marginBottom: '24px', padding: '16px', backgroundColor: '#f6ffed', border: '1px solid #b7eb8f', borderRadius: '8px' }}>
                          <Title level={5} style={{ color: '#52c41a', marginBottom: '12px' }}>
                            📷 第一步：食品识别结果
                          </Title>
                          <Paragraph style={{ margin: 0, whiteSpace: 'pre-wrap' }}>
                            {result.step1_ocr_result?.food_description || '识别结果获取失败'}
                          </Paragraph>
                        </div>

                        {/* 第二步：智能分析结果 */}
                        <div style={{ marginBottom: '24px', padding: '16px', backgroundColor: '#e6f7ff', border: '1px solid #91d5ff', borderRadius: '8px' }}>
                          <Title level={5} style={{ color: '#1890ff', marginBottom: '16px' }}>
                            🧠 第二步：智能分析结果
                          </Title>
                          
                          {result.step2_smart_analysis && (
                            <div>
                              {/* 整体建议 */}
                              <div style={{ marginBottom: '16px' }}>
                                <Tag color={result.step2_smart_analysis.overall_recommendation === '适合' ? 'green' : 
                                          result.step2_smart_analysis.overall_recommendation === '谨慎' ? 'orange' : 'red'}
                                     style={{ fontSize: '14px', padding: '4px 12px', marginBottom: '8px' }}>
                                  {result.step2_smart_analysis.overall_recommendation}
                                </Tag>
                                <Paragraph style={{ margin: 0, fontWeight: 'bold' }}>
                                  {result.step2_smart_analysis.safety_assessment}
                                </Paragraph>
                              </div>

                              {/* 健康考虑 */}
                              <div style={{ marginBottom: '16px' }}>
                                <Title level={5} style={{ marginBottom: '8px' }}>健康考虑</Title>
                                <Paragraph style={{ margin: 0 }}>
                                  {result.step2_smart_analysis.health_considerations}
                                </Paragraph>
                              </div>

                              {/* 药物相互作用 */}
                              <div style={{ marginBottom: '16px' }}>
                                <Title level={5} style={{ marginBottom: '8px' }}>药物相互作用</Title>
                                <Paragraph style={{ margin: 0 }}>
                                  {result.step2_smart_analysis.medication_interactions}
                                </Paragraph>
                              </div>

                              {/* 具体建议 */}
                              <div style={{ marginBottom: '16px' }}>
                                <Title level={5} style={{ marginBottom: '8px' }}>具体建议</Title>
                                <Paragraph style={{ margin: 0 }}>
                                  {result.step2_smart_analysis.specific_advice}
                                </Paragraph>
                              </div>

                              {/* 风险因素 */}
                              {result.step2_smart_analysis.risk_factors && result.step2_smart_analysis.risk_factors.length > 0 && (
                                <div style={{ marginBottom: '16px' }}>
                                  <Title level={5} style={{ marginBottom: '8px' }}>风险因素</Title>
                                  <div>
                                    {result.step2_smart_analysis.risk_factors.map((risk, index) => (
                                      <Tag key={index} color="red" style={{ marginBottom: '4px' }}>
                                        {risk}
                                      </Tag>
                                    ))}
                                  </div>
                                </div>
                              )}

                              {/* 益处 */}
                              {result.step2_smart_analysis.benefits && result.step2_smart_analysis.benefits.length > 0 && (
                                <div style={{ marginBottom: '16px' }}>
                                  <Title level={5} style={{ marginBottom: '8px' }}>益处</Title>
                                  <div>
                                    {result.step2_smart_analysis.benefits.map((benefit, index) => (
                                      <Tag key={index} color="green" style={{ marginBottom: '4px' }}>
                                        {benefit}
                                      </Tag>
                                    ))}
                                  </div>
                                </div>
                              )}

                              {/* 食用建议 */}
                              <div style={{ marginBottom: '16px' }}>
                                <Title level={5} style={{ marginBottom: '8px' }}>食用建议</Title>
                                <Paragraph style={{ margin: 0 }}>
                                  {result.step2_smart_analysis.dosage_suggestion}
                                </Paragraph>
                              </div>

                              {/* 食用时间建议 */}
                              <div style={{ marginBottom: '16px' }}>
                                <Title level={5} style={{ marginBottom: '8px' }}>食用时间建议</Title>
                                <Paragraph style={{ margin: 0 }}>
                                  {result.step2_smart_analysis.timing_advice}
                                </Paragraph>
                              </div>

                              {/* 替代建议 */}
                              <div style={{ marginBottom: '16px' }}>
                                <Title level={5} style={{ marginBottom: '8px' }}>替代建议</Title>
                                <Paragraph style={{ margin: 0 }}>
                                  {result.step2_smart_analysis.alternatives}
                                </Paragraph>
                              </div>
                            </div>
                          )}
                        </div>
                      </div>
                    ) : (
                      <div>
                        <Paragraph style={{ whiteSpace: 'pre-wrap' }}>
                          {result.result}
                        </Paragraph>
                        {result.analysis && (
                          <div>
                            <Title level={5}>分析结果</Title>
                            <Paragraph style={{ whiteSpace: 'pre-wrap' }}>
                              {result.analysis}
                            </Paragraph>
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                </div>
              </Card>
            )}
          </div>
        </div>
      )
    },
    {
      key: 'history',
      label: '检测历史',
      children: (
        <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
          <div style={{ marginBottom: '20px', flexShrink: 0 }}>
            <Title level={3}>食品检测历史</Title>
            <Paragraph type="secondary">
              查看您的所有食品检测记录，包括智能分析结果
            </Paragraph>
          </div>
          
          <div style={{ flex: 1, minHeight: 0 }}>
            {history.length === 0 ? (
              <div style={{ 
                height: '100%', 
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center',
                flexDirection: 'column'
              }}>
                <Empty 
                  description="暂无检测记录"
                  image={Empty.PRESENTED_IMAGE_SIMPLE}
                >
                  <Button type="primary" onClick={() => setActiveTab('upload')}>
                    开始检测
                  </Button>
                </Empty>
              </div>
            ) : (
              <div style={{ height: '100%', overflow: 'auto' }}>
                <List
                  itemLayout="horizontal"
                  dataSource={history}
                  pagination={{
                    pageSize: 10,
                    showSizeChanger: true,
                    showQuickJumper: true,
                    showTotal: (total) => `共 ${total} 条记录`,
                    position: 'bottom'
                  }}
                  renderItem={(item) => (
                    <List.Item style={{ padding: '16px 0' }}>
                      <Card 
                        style={{ width: '100%' }}
                        bodyStyle={{ padding: '16px' }}
                      >
                        <List.Item.Meta
                          avatar={
                            <Avatar 
                              size={48}
                              icon={getSafetyIcon(item.is_safe)} 
                              style={{ 
                                backgroundColor: item.is_safe === 'safe' ? '#52c41a' : 
                                               item.is_safe === 'warning' ? '#faad14' : '#ff4d4f'
                              }} 
                            />
                          }
                          title={
                            <div style={{ display: 'flex', alignItems: 'center', gap: '12px', marginBottom: '8px' }}>
                              <span style={{ fontSize: '16px', fontWeight: 'bold' }}>检测记录 #{item.id}</span>
                              <Tag color={getSafetyColor(item.is_safe)} style={{ fontSize: '12px' }}>
                                {getSafetyText(item.is_safe)}
                              </Tag>
                              <span style={{ fontSize: '12px', color: '#666' }}>
                                {new Date(item.created_at).toLocaleString()}
                              </span>
                            </div>
                          }
                          description={
                            <div>
                              <Paragraph 
                                ellipsis={{ rows: 3, expandable: true }}
                                style={{ margin: 0, fontSize: '14px' }}
                              >
                                {item.result}
                              </Paragraph>
                              {item.analysis && (
                                <div style={{ marginTop: '12px' }}>
                                  <Tag color="blue" style={{ fontSize: '11px' }}>
                                    智能分析
                                  </Tag>
                                  <span style={{ fontSize: '12px', color: '#666', marginLeft: '8px' }}>
                                    已生成个性化建议
                                  </span>
                                </div>
                              )}
                            </div>
                          }
                        />
                      </Card>
                    </List.Item>
                  )}
                />
              </div>
            )}
          </div>
        </div>
      )
    }
  ]

  return (
    <div style={{ height: '100%', padding: '24px' }}>
      <div style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
        <Tabs 
          activeKey={activeTab} 
          onChange={setActiveTab}
          items={tabItems}
          style={{ flex: 1, display: 'flex', flexDirection: 'column' }}
          tabBarStyle={{ marginBottom: '16px', flexShrink: 0 }}
        />
      </div>
    </div>
  )
}

export default OCRUpload