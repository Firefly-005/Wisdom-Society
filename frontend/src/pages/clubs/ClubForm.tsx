import React, { useState, useEffect } from 'react';
import {
  Card,
  Form,
  Input,
  Select,
  Button,
  Upload,
  Typography,
  message,
  Spin,
  Space,
  Divider,
} from 'antd';
import {
  UploadOutlined,
  ArrowLeftOutlined,
  EyeOutlined,
} from '@ant-design/icons';
import { useNavigate, useParams } from 'react-router-dom';
import { createClubApi, updateClubApi, getClubApi } from '../../api/clubs';
import type { ClubItem } from '../../api/clubs';
import './ClubForm.css';

const { Title, Text } = Typography;
const { TextArea } = Input;

const CATEGORIES = [
  { value: '学术科技', label: '学术科技' },
  { value: '体育竞技', label: '体育竞技' },
  { value: '文艺艺术', label: '文艺艺术' },
  { value: '公益实践', label: '公益实践' },
  { value: '综合', label: '综合' },
];

const ClubForm: React.FC = () => {
  const { clubId } = useParams<{ clubId: string }>();
  const isEdit = !!clubId;
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [logoUrl, setLogoUrl] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    if (isEdit && clubId) {
      const fetchClub = async () => {
        setLoading(true);
        try {
          const res = await getClubApi(clubId);
          const club = res as unknown as ClubItem;
          form.setFieldsValue({
            name: club.name,
            category: club.category,
            description: club.description,
          });
          setLogoUrl(club.logo || '');
        } catch {
          message.error('获取社团信息失败');
        } finally {
          setLoading(false);
        }
      };
      fetchClub();
    }
  }, [clubId, isEdit, form]);

  const handleSubmit = async (values: any) => {
    setSubmitting(true);
    try {
      const data = {
        ...values,
        logo: logoUrl,
      };

      if (isEdit && clubId) {
        await updateClubApi(clubId, data);
        message.success('社团信息已更新');
      } else {
        await createClubApi(data);
        message.success('社团创建成功');
      }
      navigate('/clubs');
    } catch {
      message.error(isEdit ? '更新失败' : '创建失败');
    } finally {
      setSubmitting(false);
    }
  };

  if (loading) {
    return (
      <div className="club-form-loading">
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div className="club-form-container">
      <Button
        type="text"
        icon={<ArrowLeftOutlined />}
        onClick={() => navigate('/clubs')}
        className="back-btn"
      >
        返回列表
      </Button>

      <Card className="club-form-card">
        <Title level={4} style={{ marginBottom: 8 }}>
          {isEdit ? '编辑社团' : '创建社团'}
        </Title>
        <Text type="secondary" style={{ display: 'block', marginBottom: 24 }}>
          {isEdit ? '修改社团的基本信息' : '填写以下信息创建一个新的社团'}
        </Text>

        <Form
          form={form}
          layout="vertical"
          onFinish={handleSubmit}
          autoComplete="off"
          className="club-form"
          initialValues={{ category: '综合' }}
        >
          <Form.Item
            name="name"
            label="社团名称"
            rules={[
              { required: true, message: '请输入社团名称' },
              { min: 2, message: '名称至少2个字符' },
              { max: 50, message: '名称不超过50个字符' },
            ]}
          >
            <Input placeholder="请输入社团名称" maxLength={50} showCount />
          </Form.Item>

          <Form.Item
            name="category"
            label="社团分类"
            rules={[{ required: true, message: '请选择社团分类' }]}
          >
            <Select placeholder="请选择分类" options={CATEGORIES} />
          </Form.Item>

          <Form.Item label="社团Logo">
            <Upload
              listType="picture-card"
              showUploadList={false}
              beforeUpload={(file) => {
                // 模拟上传 - 实际应对接文件上传API
                const reader = new FileReader();
                reader.onload = (e) => {
                  setLogoUrl(e.target?.result as string);
                };
                reader.readAsDataURL(file);
                return false;
              }}
            >
              {logoUrl ? (
                <img src={logoUrl} alt="logo" style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
              ) : (
                <div>
                  <UploadOutlined />
                  <div style={{ marginTop: 8 }}>上传Logo</div>
                </div>
              )}
            </Upload>
          </Form.Item>

          <Form.Item
            name="description"
            label="社团简介"
            rules={[
              { required: true, message: '请输入社团简介' },
              { max: 500, message: '简介不超过500个字符' },
            ]}
          >
            <TextArea
              rows={4}
              placeholder="请描述社团的宗旨、活动内容等"
              maxLength={500}
              showCount
            />
          </Form.Item>

          <Divider />

          <div className="form-actions">
            <Space>
              <Button onClick={() => navigate('/clubs')}>取消</Button>
              <Button
                type="primary"
                htmlType="submit"
                loading={submitting}
                className="submit-btn"
              >
                {isEdit ? '保存修改' : '创建社团'}
              </Button>
            </Space>
          </div>
        </Form>
      </Card>
    </div>
  );
};

export default ClubForm;