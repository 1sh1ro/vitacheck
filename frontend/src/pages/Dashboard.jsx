import React, { useState, useEffect } from 'react'
import { 
  Card, 
  Row, 
  Col, 
  Statistic, 
  Select, 
  DatePicker, 
  Typography,
  Spin,
  Empty,
  Button,
  Alert,
  Divider,
  List,
  Tag,
  message,
  Progress,
  Steps
} from 'antd'
import { 
  HeartOutlined, 
  MedicineBoxOutlined, 
  CameraOutlined,
  ArrowUpOutlined,
  ArrowDownOutlined,
  RobotOutlined,
  ReloadOutlined
} from '@ant-design/icons'
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar } from 'recharts'
import api from '../services/api'
import dayjs from 'dayjs'

const { Title } = Typography
const { RangePicker } = DatePicker

function Dashboard() {
  const [chartData, setChartData] = useState({})
  const [loading, setLoading] = useState(false)
  const [selectedType, setSelectedType] = useState('all')
  const [dateRange, setDateRange] = useState([dayjs().subtract(30, 'day'), dayjs()])
  const [stats, setStats] = useState({
    totalRecords: 0,
    activeMedications: 0,
    recentChecks: 0
  })
  
      // AI分析相关状态
      const [aiAnalysis, setAiAnalysis] = useState(null)
      const [analyzing, setAnalyzing] = useState(false)
      const [analysisHistory, setAnalysisHistory] = useState([])
      const [historyLoading, setHistoryLoading] = useState(false)
      
      // 进度条相关状态
      const [progress, setProgress] = useState(0)
      const [currentStep, setCurrentStep] = useState(0)
      const [stepStatus, setStepStatus] = useState('process')
      const [progressText, setProgressText] = useState('')

      // 分析步骤定义
      const analysisSteps = [
        { title: '数据收集', description: '正在收集您的健康数据...' },
        { title: '用药分析', description: '正在分析您的用药记录...' },
        { title: '趋势分析', description: '正在分析健康数据趋势...' },
        { title: '风险评估', description: '正在评估健康风险...' },
        { title: 'AI分析', description: 'AI正在生成个性化建议...' },
        { title: '生成报告', description: '正在生成健康分析报告...' },
        { title: '完成分析', description: '分析完成！' }
      ]

      // 进度条更新函数
      const updateProgress = (step, text, status = 'process') => {
        setCurrentStep(step)
        setProgressText(text)
        setStepStatus(status)
        setProgress((step + 1) * 14.3) // 7个步骤，每个步骤14.3%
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
        }, 1000) // 每1000ms更新一次
        
        return interval
      }

  const fetchChartData = async () => {
    setLoading(true)
    try {
      const response = await api.get('/health/charts', {
        params: {
          type: selectedType,
          days: dateRange[1].diff(dateRange[0], 'day')
        }
      })
      setChartData(response.data.data)
    } catch (error) {
      console.error('获取图表数据失败:', error)
    } finally {
      setLoading(false)
    }
  }

  const fetchStats = async () => {
    try {
      const [recordsRes, medicationsRes, checksRes] = await Promise.all([
        api.get('/health/records'),
        api.get('/medication/list'),
        api.get('/ocr/food-history')
      ])
      
      setStats({
        totalRecords: recordsRes.data.length,
        activeMedications: medicationsRes.data.filter(m => m.is_active).length,
        recentChecks: checksRes.data.filter(c => 
          dayjs(c.created_at).isAfter(dayjs().subtract(7, 'day'))
        ).length
      })
    } catch (error) {
      console.error('获取统计数据失败:', error)
    }
  }

      // AI分析功能
      const handleAiAnalysis = async () => {
        setAnalyzing(true)
        
        // 重置进度条
        setProgress(0)
        setCurrentStep(0)
        setStepStatus('process')
        setProgressText('')
        
        // 开始模拟进度条
        const progressInterval = simulateProgress()
        
        try {
          // 步骤1: 数据收集
          updateProgress(0, '正在收集您的健康数据...')
          await new Promise(resolve => setTimeout(resolve, 1000))
          
          // 步骤2: 用药分析
          updateProgress(1, '正在分析您的用药记录...')
          await new Promise(resolve => setTimeout(resolve, 1000))
          
          // 步骤3: 趋势分析
          updateProgress(2, '正在分析健康数据趋势...')
          await new Promise(resolve => setTimeout(resolve, 1000))
          
          // 步骤4: 风险评估
          updateProgress(3, '正在评估健康风险...')
          await new Promise(resolve => setTimeout(resolve, 1000))
          
          // 步骤5: AI分析
          updateProgress(4, 'AI正在生成个性化建议...')
          console.log('开始AI分析...')
          const response = await api.post('/health-analysis/analyze-overview')
          console.log('AI分析响应:', response.data)
          
          // 步骤6: 生成报告
          updateProgress(5, '正在生成健康分析报告...')
          await new Promise(resolve => setTimeout(resolve, 1000))
          
          // 步骤7: 完成
          updateProgress(6, '分析完成！', 'finish')
          setAiAnalysis(response.data.analysis)
          message.success('AI分析完成！')
          
          // 分析完成后刷新历史记录
          fetchAnalysisHistory()
        } catch (error) {
          clearInterval(progressInterval)
          setStepStatus('error')
          setProgressText('分析失败')
          console.error('AI分析错误:', error)
          console.error('错误响应:', error.response?.data)
          
          let errorMessage = 'AI分析失败'
          if (error.response?.data?.detail) {
            errorMessage += ': ' + error.response.data.detail
          } else if (error.message) {
            errorMessage += ': ' + error.message
          } else {
            errorMessage += ': 未知错误'
          }
          
          message.error(errorMessage)
        } finally {
          setAnalyzing(false)
          clearInterval(progressInterval)
        }
      }

  // 获取AI分析历史记录
  const fetchAnalysisHistory = async () => {
    setHistoryLoading(true)
    try {
      const response = await api.get('/health-analysis/analysis-history')
      setAnalysisHistory(response.data.analyses)
    } catch (error) {
      console.error('获取分析历史失败:', error)
    } finally {
      setHistoryLoading(false)
    }
  }

  useEffect(() => {
    fetchChartData()
    fetchStats()
    fetchAnalysisHistory()
  }, [selectedType, dateRange])

  const healthTypes = [
    { value: 'all', label: '全部' },
    { value: '血压', label: '血压' },
    { value: '血糖', label: '血糖' },
    { value: '体重', label: '体重' },
    { value: '心率', label: '心率' },
    { value: '体温', label: '体温' },
  ]

  const formatChartData = (data) => {
    if (!data || Object.keys(data).length === 0) return []
    
    const allDates = new Set()
    Object.values(data).forEach(records => {
      records.forEach(record => allDates.add(record.date.split('T')[0]))
    })
    
    const sortedDates = Array.from(allDates).sort()
    
    return sortedDates.map(date => {
      const result = { date: dayjs(date).format('MM-DD') }
      Object.keys(data).forEach(type => {
        const record = data[type].find(r => r.date.startsWith(date))
        result[type] = record ? record.value : null
      })
      return result
    })
  }

  const getLatestValue = (type) => {
    if (!chartData[type] || chartData[type].length === 0) return null
    return chartData[type][chartData[type].length - 1]?.value
  }

  const getTrend = (type) => {
    if (!chartData[type] || chartData[type].length < 2) return null
    const latest = chartData[type][chartData[type].length - 1]?.value
    const previous = chartData[type][chartData[type].length - 2]?.value
    if (latest && previous) {
      return latest > previous ? 'up' : 'down'
    }
    return null
  }

  const chartDataFormatted = formatChartData(chartData)
  const availableTypes = Object.keys(chartData).filter(type => chartData[type].length > 0)

  return (
    <div>
      <Title level={2}>健康数据概览</Title>
      
      {/* 统计卡片 */}
      <Row gutter={[16, 16]} style={{ marginBottom: '24px' }}>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic
              title="健康记录总数"
              value={stats.totalRecords}
              prefix={<HeartOutlined style={{ color: '#1890ff' }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic
              title="正在服用药物"
              value={stats.activeMedications}
              prefix={<MedicineBoxOutlined style={{ color: '#52c41a' }} />}
            />
          </Card>
        </Col>
        <Col xs={24} sm={8}>
          <Card>
            <Statistic
              title="本周检测次数"
              value={stats.recentChecks}
              prefix={<CameraOutlined style={{ color: '#faad14' }} />}
            />
          </Card>
        </Col>
      </Row>

      {/* 图表控制 */}
      <Card style={{ marginBottom: '24px' }}>
        <Row gutter={[16, 16]} align="middle">
          <Col>
            <span>健康指标类型：</span>
            <Select
              value={selectedType}
              onChange={setSelectedType}
              style={{ width: 120, marginLeft: 8 }}
            >
              {healthTypes.map(type => (
                <Select.Option key={type.value} value={type.value}>
                  {type.label}
                </Select.Option>
              ))}
            </Select>
          </Col>
          <Col>
            <span>时间范围：</span>
            <RangePicker
              value={dateRange}
              onChange={setDateRange}
              style={{ marginLeft: 8 }}
            />
          </Col>
        </Row>
      </Card>

      {/* 最新数值卡片 */}
      {availableTypes.length > 0 && (
        <Row gutter={[16, 16]} style={{ marginBottom: '24px' }}>
          {availableTypes.map(type => {
            const latestValue = getLatestValue(type)
            const trend = getTrend(type)
            const unit = chartData[type][0]?.unit || ''
            
            return (
              <Col xs={24} sm={12} md={8} lg={6} key={type}>
                <Card>
                  <Statistic
                    title={type}
                    value={latestValue}
                    suffix={unit}
                    prefix={
                      trend === 'up' ? 
                        <ArrowUpOutlined style={{ color: '#ff4d4f' }} /> :
                        trend === 'down' ? 
                        <ArrowDownOutlined style={{ color: '#52c41a' }} /> :
                        null
                    }
                  />
                </Card>
              </Col>
            )
          })}
        </Row>
      )}

      {/* 图表 */}
      <Row gutter={[16, 16]}>
        <Col xs={24} lg={16}>
          <Card title="健康数据趋势" loading={loading}>
            {chartDataFormatted.length > 0 ? (
              <div style={{ height: '300px' }}>
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={chartDataFormatted}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="date" />
                    <YAxis />
                    <Tooltip />
                    {availableTypes.map((type, index) => (
                      <Line
                        key={type}
                        type="monotone"
                        dataKey={type}
                        stroke={`hsl(${index * 60}, 70%, 50%)`}
                        strokeWidth={2}
                        dot={{ r: 4 }}
                        connectNulls={false}
                      />
                    ))}
                  </LineChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <Empty description="暂无数据" />
            )}
          </Card>
        </Col>
        
        <Col xs={24} lg={8}>
          <Card title="数据分布" loading={loading}>
            {availableTypes.length > 0 ? (
              <div style={{ height: '300px' }}>
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={availableTypes.map(type => ({
                    name: type,
                    count: chartData[type].length
                  }))}>
                    <CartesianGrid strokeDasharray="3 3" />
                    <XAxis dataKey="name" />
                    <YAxis />
                    <Tooltip />
                    <Bar dataKey="count" fill="#1890ff" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            ) : (
              <Empty description="暂无数据" />
            )}
          </Card>
        </Col>
      </Row>

          {/* AI健康分析 */}
          <Row gutter={[16, 16]} style={{ marginTop: '24px' }}>
            <Col span={24}>
              <Card 
                title={
                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                    <div style={{ display: 'flex', alignItems: 'center' }}>
                      <RobotOutlined style={{ marginRight: '8px', color: '#1890ff' }} />
                      <span>AI健康分析</span>
                      {analysisHistory.length > 0 && (
                        <Tag color="blue" style={{ marginLeft: '8px' }}>
                          历史记录: {analysisHistory.length} 条
                        </Tag>
                      )}
                    </div>
                    <Button 
                      type="primary" 
                      icon={<RobotOutlined />}
                      loading={analyzing}
                      onClick={handleAiAnalysis}
                    >
                      {analyzing ? '分析中...' : '开始AI分析'}
                    </Button>
                  </div>
                }
              >
            {analyzing && (
              <div style={{ textAlign: 'center', padding: '40px' }}>
                <div style={{ marginBottom: '24px' }}>
                  <Title level={4}>AI正在分析您的健康数据...</Title>
                  <p>请稍候，这可能需要30-60秒</p>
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
              </div>
            )}

            {aiAnalysis && !analyzing && (
              <div>
                {/* 整体评估 */}
                {aiAnalysis.overall_assessment && (
                  <Alert
                    message="整体健康状况评估"
                    description={aiAnalysis.overall_assessment}
                    type="info"
                    showIcon
                    style={{ marginBottom: '20px' }}
                  />
                )}

                {/* 关键发现 */}
                {aiAnalysis.key_findings && aiAnalysis.key_findings.length > 0 && (
                  <div style={{ marginBottom: '20px' }}>
                    <Title level={4}>🔍 关键发现</Title>
                    <List
                      dataSource={aiAnalysis.key_findings}
                      renderItem={(item, index) => (
                        <List.Item>
                          <Tag color="blue">{index + 1}</Tag>
                          {item}
                        </List.Item>
                      )}
                    />
                  </div>
                )}

                <Row gutter={[16, 16]}>
                  {/* 饮食建议 */}
                  <Col xs={24} md={12}>
                    <Card title="🍎 饮食建议" size="small">
                      <Typography.Paragraph>
                        {aiAnalysis.dietary_recommendations || '暂无具体饮食建议'}
                      </Typography.Paragraph>
                    </Card>
                  </Col>

                  {/* 生活方式建议 */}
                  <Col xs={24} md={12}>
                    <Card title="🏃 生活方式建议" size="small">
                      <Typography.Paragraph>
                        {aiAnalysis.lifestyle_suggestions || '暂无具体生活方式建议'}
                      </Typography.Paragraph>
                    </Card>
                  </Col>

                  {/* 用药建议 */}
                  <Col xs={24} md={12}>
                    <Card title="💊 用药建议" size="small">
                      <Typography.Paragraph>
                        {aiAnalysis.medication_advice || '暂无用药建议'}
                      </Typography.Paragraph>
                    </Card>
                  </Col>

                  {/* 风险因素 */}
                  <Col xs={24} md={12}>
                    <Card title="⚠️ 风险因素" size="small">
                      <Typography.Paragraph>
                        {aiAnalysis.risk_factors || '暂无发现明显风险因素'}
                      </Typography.Paragraph>
                    </Card>
                  </Col>
                </Row>

                {/* 改善建议 */}
                {aiAnalysis.improvement_areas && (
                  <div style={{ marginTop: '20px' }}>
                    <Title level={4}>📈 需要改善的方面</Title>
                    <Typography.Paragraph>
                      {aiAnalysis.improvement_areas}
                    </Typography.Paragraph>
                  </div>
                )}

                {/* 下一步建议 */}
                {aiAnalysis.next_steps && (
                  <div style={{ marginTop: '20px' }}>
                    <Title level={4}>🎯 下一步建议</Title>
                    <Typography.Paragraph>
                      {aiAnalysis.next_steps}
                    </Typography.Paragraph>
                  </div>
                )}

                {/* 详细分析 */}
                {aiAnalysis.detailed_analysis && (
                  <div style={{ marginTop: '20px' }}>
                    <Divider />
                    <Title level={4}>📋 详细分析</Title>
                    <div style={{ 
                      backgroundColor: '#f5f5f5', 
                      padding: '16px', 
                      borderRadius: '8px',
                      fontFamily: 'monospace',
                      fontSize: '14px',
                      whiteSpace: 'pre-wrap',
                      overflow: 'auto',
                      maxHeight: '400px'
                    }}>
                      {aiAnalysis.detailed_analysis}
                    </div>
                  </div>
                )}

                <div style={{ textAlign: 'center', marginTop: '20px' }}>
                  <Button 
                    icon={<ReloadOutlined />}
                    onClick={handleAiAnalysis}
                    loading={analyzing}
                  >
                    重新分析
                  </Button>
                </div>
              </div>
            )}

                {!aiAnalysis && !analyzing && (
                  <div>
                    <div style={{ textAlign: 'center', padding: '40px' }}>
                      <RobotOutlined style={{ fontSize: '48px', color: '#d9d9d9', marginBottom: '16px' }} />
                      <Title level={4} type="secondary">AI健康分析</Title>
                      <Typography.Paragraph type="secondary">
                        基于您的健康数据和用药记录，AI将为您提供个性化的健康建议
                      </Typography.Paragraph>
                      <Button 
                        type="primary" 
                        icon={<RobotOutlined />}
                        onClick={handleAiAnalysis}
                      >
                        开始AI分析
                      </Button>
                    </div>

                    {/* 历史分析记录 */}
                    {analysisHistory.length > 0 && (
                      <div style={{ marginTop: '40px' }}>
                        <Divider />
                        <Title level={4}>📋 历史分析记录</Title>
                        <List
                          loading={historyLoading}
                          dataSource={analysisHistory}
                          renderItem={(item, index) => (
                            <List.Item>
                              <List.Item.Meta
                                title={
                                  <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                                    <span>分析记录 #{item.id}</span>
                                    <Tag color="green">{dayjs(item.created_at).format('YYYY-MM-DD HH:mm')}</Tag>
                                  </div>
                                }
                                description={
                                  <div>
                                    <Typography.Paragraph ellipsis={{ rows: 2 }}>
                                      {item.overall_assessment || '整体健康状况评估'}
                                    </Typography.Paragraph>
                                    <div style={{ marginTop: '8px' }}>
                                      <Button 
                                        size="small" 
                                        onClick={() => setAiAnalysis(item)}
                                      >
                                        查看详情
                                      </Button>
                                    </div>
                                  </div>
                                }
                              />
                            </List.Item>
                          )}
                        />
                      </div>
                    )}
                  </div>
                )}
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default Dashboard
