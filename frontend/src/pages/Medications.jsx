import React, { useState, useEffect } from 'react'
import { 
  Card, 
  Table, 
  Button, 
  Modal, 
  Form, 
  Input, 
  DatePicker, 
  Switch, 
  message,
  Space,
  Popconfirm,
  Tag,
  InputNumber
} from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, SearchOutlined } from '@ant-design/icons'
import api from '../services/api'
import dayjs from 'dayjs'

function Medications() {
  const [medications, setMedications] = useState([])
  const [loading, setLoading] = useState(false)
  const [modalVisible, setModalVisible] = useState(false)
  const [conflictModalVisible, setConflictModalVisible] = useState(false)
  const [editingMedication, setEditingMedication] = useState(null)
  const [conflictResult, setConflictResult] = useState(null)
  const [form] = Form.useForm()

  const fetchMedications = async () => {
    setLoading(true)
    try {
      const response = await api.get('/medication/list')
      setMedications(response.data)
    } catch (error) {
      message.error('获取用药记录失败')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchMedications()
  }, [])

  const handleAdd = () => {
    setEditingMedication(null)
    form.resetFields()
    setModalVisible(true)
  }

  const handleEdit = (medication) => {
    setEditingMedication(medication)
    form.setFieldsValue({
      ...medication,
      start_date: dayjs(medication.start_date),
      end_date: medication.end_date ? dayjs(medication.end_date) : null
    })
    setModalVisible(true)
  }

  const handleDelete = async (id) => {
    try {
      await api.delete(`/medication/list/${id}`)
      message.success('删除成功')
      fetchMedications()
    } catch (error) {
      message.error('删除失败')
    }
  }

  const handleSubmit = async (values) => {
    try {
      const data = {
        ...values,
        start_date: values.start_date.toISOString(),
        end_date: values.end_date ? values.end_date.toISOString() : null
      }

      if (editingMedication) {
        await api.put(`/medication/list/${editingMedication.id}`, data)
        message.success('更新成功')
      } else {
        await api.post('/medication/list', data)
        message.success('添加成功')
      }

      setModalVisible(false)
      fetchMedications()
    } catch (error) {
      message.error(editingMedication ? '更新失败' : '添加失败')
    }
  }

  const handleConflictCheck = async (medicationName) => {
    try {
      const response = await api.post('/medication/check-conflict', null, {
        params: { medication_name: medicationName }
      })
      setConflictResult(response.data)
      setConflictModalVisible(true)
    } catch (error) {
      message.error('冲突检测失败')
    }
  }

  const columns = [
    {
      title: '药品名称',
      dataIndex: 'name',
      key: 'name',
      render: (name) => <Tag color="blue">{name}</Tag>
    },
    {
      title: '剂量',
      dataIndex: 'dosage',
      key: 'dosage'
    },
    {
      title: '服用频率',
      dataIndex: 'frequency',
      key: 'frequency'
    },
    {
      title: '开始日期',
      dataIndex: 'start_date',
      key: 'start_date',
      render: (date) => dayjs(date).format('YYYY-MM-DD')
    },
    {
      title: '结束日期',
      dataIndex: 'end_date',
      key: 'end_date',
      render: (date) => date ? dayjs(date).format('YYYY-MM-DD') : '-'
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (isActive) => (
        <Tag color={isActive ? 'green' : 'red'}>
          {isActive ? '正在服用' : '已停用'}
        </Tag>
      )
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
          <Button 
            type="link" 
            icon={<SearchOutlined />} 
            onClick={() => handleConflictCheck(record.name)}
          >
            冲突检测
          </Button>
          <Popconfirm
            title="确定要删除这条用药记录吗？"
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

  return (
    <div className="card-container">
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '20px' }}>
        <h2>用药管理</h2>
        <Button type="primary" icon={<PlusOutlined />} onClick={handleAdd}>
          添加用药
        </Button>
      </div>

      <Table
        columns={columns}
        dataSource={medications}
        rowKey="id"
        loading={loading}
        pagination={{
          pageSize: 10,
          showSizeChanger: true,
          showQuickJumper: true,
          showTotal: (total) => `共 ${total} 条记录`
        }}
      />

      {/* 添加/编辑用药记录模态框 */}
      <Modal
        title={editingMedication ? '编辑用药记录' : '添加用药记录'}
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
            name="name"
            label="药品名称"
            rules={[{ required: true, message: '请输入药品名称' }]}
          >
            <Input placeholder="请输入药品名称" />
          </Form.Item>

          <Form.Item
            name="dosage"
            label="剂量"
            rules={[{ required: true, message: '请输入剂量' }]}
          >
            <Input placeholder="例如：10mg" />
          </Form.Item>

          <Form.Item
            name="frequency"
            label="服用频率"
            rules={[{ required: true, message: '请输入服用频率' }]}
          >
            <Input placeholder="例如：每日3次，每次1片" />
          </Form.Item>

          <Form.Item
            name="start_date"
            label="开始日期"
            rules={[{ required: true, message: '请选择开始日期' }]}
          >
            <DatePicker
              style={{ width: '100%' }}
              format="YYYY-MM-DD"
            />
          </Form.Item>

          <Form.Item
            name="end_date"
            label="结束日期"
          >
            <DatePicker
              style={{ width: '100%' }}
              format="YYYY-MM-DD"
            />
          </Form.Item>

          <Form.Item
            name="is_active"
            label="正在服用"
            valuePropName="checked"
            initialValue={true}
          >
            <Switch />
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
                {editingMedication ? '更新' : '添加'}
              </Button>
              <Button onClick={() => setModalVisible(false)}>
                取消
              </Button>
            </Space>
          </Form.Item>
        </Form>
      </Modal>

      {/* 冲突检测结果模态框 */}
      <Modal
        title="用药冲突检测结果"
        open={conflictModalVisible}
        onCancel={() => setConflictModalVisible(false)}
        footer={[
          <Button key="close" onClick={() => setConflictModalVisible(false)}>
            关闭
          </Button>
        ]}
        width={700}
      >
        {conflictResult && (
          <div>
            <h4>检测药品：{conflictResult.medication}</h4>
            
            {conflictResult.conflicts.length > 0 && (
              <div style={{ marginBottom: '20px' }}>
                <h5 style={{ color: '#ff4d4f' }}>⚠️ 发现严重冲突：</h5>
                {conflictResult.conflicts.map((conflict, index) => (
                  <div key={index} style={{ 
                    padding: '10px', 
                    background: '#fff2f0', 
                    border: '1px solid #ffccc7',
                    borderRadius: '4px',
                    marginBottom: '10px'
                  }}>
                    <strong>{conflict.medication1}</strong> 与 <strong>{conflict.medication2}</strong>
                    <br />
                    {conflict.description}
                  </div>
                ))}
              </div>
            )}

            {conflictResult.warnings.length > 0 && (
              <div style={{ marginBottom: '20px' }}>
                <h5 style={{ color: '#faad14' }}>⚠️ 注意事项：</h5>
                {conflictResult.warnings.map((warning, index) => (
                  <div key={index} style={{ 
                    padding: '10px', 
                    background: '#fffbe6', 
                    border: '1px solid #ffe58f',
                    borderRadius: '4px',
                    marginBottom: '10px'
                  }}>
                    {warning.description}
                  </div>
                ))}
              </div>
            )}

            {conflictResult.conflicts.length === 0 && conflictResult.warnings.length === 0 && (
              <div style={{ 
                padding: '20px', 
                textAlign: 'center',
                color: '#52c41a'
              }}>
                ✅ 未发现明显的药物相互作用
              </div>
            )}

            <div>
              <h5>当前正在服用的药物：</h5>
              <div>
                {conflictResult.active_medications.length > 0 ? (
                  conflictResult.active_medications.map((med, index) => (
                    <Tag key={index} color="blue" style={{ marginBottom: '5px' }}>
                      {med}
                    </Tag>
                  ))
                ) : (
                  <span style={{ color: '#999' }}>暂无正在服用的药物</span>
                )}
              </div>
            </div>
          </div>
        )}
      </Modal>
    </div>
  )
}

export default Medications
