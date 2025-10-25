import React, { useState, useEffect } from 'react'
import { 
  Card, 
  Table, 
  Button, 
  Modal, 
  Form, 
  Input, 
  InputNumber, 
  DatePicker, 
  Select, 
  message,
  Space,
  Popconfirm,
  Tag,
  Upload,
  Tabs,
  Spin,
  Alert,
  Typography,
  Divider
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, UploadOutlined, FileTextOutlined } from '@ant-design/icons'
import api from '../services/api'
import dayjs from 'dayjs'

const { Title, Paragraph } = Typography

const { Option } = Select

function HealthRecords() {
  const [records, setRecords] = useState([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [editingRecord, setEditingRecord] = useState(null)
  const [form] = Form.useForm()
  
  // 体检单分析相关状态
  const [reportAnalysis, setReportAnalysis] = useState(null)
  const [analyzing, setAnalyzing] = useState(false)
  const [reportHistory, setReportHistory] = useState([])

  const healthTypes = [
    { value: '血压', unit: 'mmHg' },
    { value: '血糖', unit: 'mg/dL' },
    { value: '体重', unit: 'kg' },
    { value: '身高', unit: 'cm' },
    { value: '心率', unit: 'bpm' },
    { value: '体温', unit: '°C' },
    { value: '胆固醇', unit: 'mg/dL' },
    { value: '尿酸', unit: 'mg/dL' },
  ]

  const fetchRecords = async () => {
    setLoading(true)
    try {
      const response = await api.get('/health/records')
      setRecords(response.data)
    } catch (error) {
      message.error('获取记录失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchRecords()
    fetchReportHistory()
  }, [])

  const fetchReportHistory = async () => {
    try {
      const response = await api.get('/health-ocr/report-history')
      setReportHistory(response.data.reports)
    } catch (error) {
      console.error('获取报告历史失败:', error)
    }
  }

  const handleReportUpload = async (file) => {
    setAnalyzing(true)
    setReportAnalysis(null)
    
    try {
      const formData = new FormData()
      formData.append('file', file)
      
          const response = await api.post('/health-ocr/analyze-report', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      })
      
      setReportAnalysis(response.data)
      message.success(`分析完成！识别到 ${response.data.records_created} 项健康数据`)
      
      // 刷新记录列表和历史记录
      fetchRecords()
      fetchReportHistory()
      
    } catch (error) {
      message.error('分析失败: ' + (error.response?.data?.detail || error.message))
    } finally {
      setAnalyzing(false)
    }
    
    return false // 阻止自动上传
  }

  const handleAdd = () => {
    setEditingRecord(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (record) => {
    setEditingRecord(record)
    form.setFieldsValue({
      ...record,
      date: dayjs(record.date)
    })
    setModalVisible(true)
  }

  const handleDelete = async (id) => {
    try {
      await api.delete(`/health/records/${id}`)
      message.success('删除成功')
      fetchRecords()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleSubmit = async (values) => {
    try {
      const data = {
        ...values,
        date: values.date.toISOString()
      }

      if (editingRecord) {
        await api.put(`/health/records/${editingRecord.id}`, data)
        message.success('更新成功')
      } else {
        await api.post('/health/records', data)
        message.success('添加成功')
      }

      setModalVisible(false)
      fetchRecords()
    } catch (error) {
      message.error(editingRecord ? '更新失败' : '添加失败')
    }
  }

  const columns = [
    {
      title: '类型',
      dataIndex: 'type',
      key: 'type',
      render: (type) => <Tag color="blue">{type}</Tag>
    },
    {
      title: '数值',
      dataIndex: 'value',
      key: 'value',
      render: (value, record) => `${value} ${record.unit}`
    },
    {
      title: '日期',
      dataIndex: 'date',
      key: 'date',
      render: (date) => dayjs(date).format('YYYY-MM-DD HH:mm')
    },
    {
      title: '备注',
      dataIndex: 'notes',
      key: 'notes',
      ellipsis: true
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space size="middle">
          <Button 
            type="link" 
            icon={<EditOutlined />} 
            onClick={() => handleEdit(record)}
          >
            编辑
          </Button>
          <Popconfirm
            title="确定要删除这条记录吗？"
            onConfirm={() => handleDelete(record.id)}
            okText="确定"
            cancelText="取消"
          >
            <Button type="link" danger icon={<DeleteOutlined />}>
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ]

  const tabItems = [
    {
      key: 'records',
      label: '健康记录',
      children: (
        <div>
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
            <h3>健康数据记录</h3>
            <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
              添加记录
            </Button>
          </div>

          <Table
            columns={columns}
            dataSource={records}
            rowKey="id"
            loading={loading}
            pagination={{
              pageSize: 10,
              showSizeChanger: true,
              showQuickJumper: true,
              showTotal: (total) => `共 ${total} 条记录`
            }}
          />
        </div>
      )
    },
    {
      key: 'report',
      label: '体检单分析',
      children: (
        <div>
          <Title level={3}>智能体检单分析</Title>
          <Paragraph>
            上传体检报告图片，AI将自动识别并分析其中的健康指标数据。
          </Paragraph>
          
          <Card style={{ marginBottom: '20px' }}>
            <Upload
              accept="image/*"
              beforeUpload={handleReportUpload}
              showUploadList={false}
              disabled={analyzing}
            >
              <Button 
                type="primary" 
                icon={<UploadOutlined />} 
                size="large"
                loading={analyzing}
                style={{ width: '100%', height: '60px' }}
              >
                {analyzing ? '正在分析中...' : '上传体检报告图片'}
              </Button>
            </Upload>
            <div style={{ textAlign: 'center', marginTop: '10px', color: '#666' }}>
              支持 JPG、PNG 格式，文件大小不超过 10MB
            </div>
          </Card>

          {analyzing && (
            <Card style={{ textAlign: 'center', marginBottom: '20px' }}>
              <Spin size="large" />
              <div style={{ marginTop: '16px' }}>
                <Title level={4}>AI正在分析体检报告...</Title>
                <Paragraph>请稍候，这可能需要30-60秒</Paragraph>
              </div>
            </Card>
          )}

          {reportAnalysis && (
            <div>
              <Card title="分析结果" style={{ marginBottom: '20px' }}>
                <Alert
                  message="分析完成"
                  description={`成功识别并创建了 ${reportAnalysis.records_created} 项健康数据记录`}
                  type="success"
                  showIcon
                  style={{ marginBottom: '20px' }}
                />
                
                {reportAnalysis.analysis && (
                  <div>
                    <Title level={4}>健康评估摘要</Title>
                    <Paragraph>{reportAnalysis.analysis.summary}</Paragraph>
                    
                    <Divider />
                    
                    <Title level={4}>健康建议</Title>
                    <Paragraph>{reportAnalysis.analysis.recommendations}</Paragraph>
                    
                    {reportAnalysis.analysis.health_data && reportAnalysis.analysis.health_data.length > 0 && (
                      <>
                        <Divider />
                        <Title level={4}>识别的健康指标</Title>
                        <Table
                          dataSource={reportAnalysis.analysis.health_data}
                          columns={[
                            { title: '指标名称', dataIndex: 'type', key: 'type' },
                            { title: '数值', dataIndex: 'value', key: 'value' },
                            { title: '单位', dataIndex: 'unit', key: 'unit' },
                            { 
                              title: '状态', 
                              dataIndex: 'status', 
                              key: 'status',
                              render: (status) => {
                                const color = status === '正常' ? 'green' : 
                                            status === '异常' ? 'red' : 'orange'
                                return <Tag color={color}>{status}</Tag>
                              }
                            },
                            { title: '说明', dataIndex: 'description', key: 'description' }
                          ]}
                          pagination={false}
                          size="small"
                        />
                      </>
                    )}
                  </div>
                )}
              </Card>
            </div>
          )}
        </div>
      )
    },
    {
      key: 'history',
      label: '报告历史',
      children: (
        <div>
          <Title level={3}>体检报告分析历史</Title>
          {Object.keys(reportHistory).length === 0 ? (
            <Alert message="暂无体检报告分析记录" type="info" />
          ) : (
            Object.entries(reportHistory).map(([date, reports]) => (
              <Card key={date} title={date} style={{ marginBottom: '16px' }}>
                <Table
                  dataSource={reports}
                  columns={[
                    { title: '指标', dataIndex: 'type', key: 'type' },
                    { title: '数值', dataIndex: 'value', key: 'value' },
                    { title: '单位', dataIndex: 'unit', key: 'unit' },
                    { title: '备注', dataIndex: 'notes', key: 'notes' }
                  ]}
                  pagination={false}
                  size="small"
                />
              </Card>
            ))
          )}
        </div>
      )
    }
  ]

  return (
    <div className="card-container">
      <Tabs items={tabItems} />

      <Modal
        title={editingRecord ? '编辑健康记录' : '添加健康记录'}
        open={modalVisible}
        onCancel={() => setModalVisible(false)}
        footer={null}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
        >
          <Form.Item
            name="type"
            label="健康指标类型"
            rules={[{ required: true, message: '请选择健康指标类型' }]}
          >
            <Select placeholder="请选择类型">
              {healthTypes.map(type => (
                <Option key={type.value} value={type.value}>
                  {type.value} ({type.unit})
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            name="value"
            label="数值"
            rules={[{ required: true, message: '请输入数值' }]}
          >
            <InputNumber
              style={{ width: '100%' }}
              placeholder="请输入数值"
              precision={2}
            />
          </Form.Item>

          <Form.Item
            name="date"
            label="记录日期"
            rules={[{ required: true, message: '请选择记录日期' }]}
          >
            <DatePicker
              style={{ width: '100%' }}
              showTime
              format="YYYY-MM-DD HH:mm"
            />
          </Form.Item>

          <Form.Item
            name="notes"
            label="备注"
          >
            <Input.TextArea
              rows={3}
              placeholder="请输入备注信息（可选）"
            />
          </Form.Item>

          <Form.Item>
            <Space>
              <Button type="primary" htmlType="submit">
                {editingRecord ? '更新' : '添加'}
              </Button>
              <Button onClick={() => setModalVisible(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>
    </div>
  )
}

export default HealthRecords
