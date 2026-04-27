import React from 'react';
import {
  Form,
  Input,
  Button,
  Typography,
  Select,
  message,
} from 'antd';
import {
  UserOutlined,
  LockOutlined,
  MailOutlined,
  SmileOutlined,
  EyeInvisibleOutlined,
  EyeTwoTone,
} from '@ant-design/icons';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../../stores/authStore';
import './Auth.css';

const { Title, Text } = Typography;

interface RegisterFormValues {
  username: string;
  email: string;
  full_name: string;
  password: string;
  confirmPassword: string;
  role: string;
}

const Register: React.FC = () => {
  const [form] = Form.useForm<RegisterFormValues>();
  const navigate = useNavigate();
  const { register, loading } = useAuthStore();

  const onFinish = async (values: RegisterFormValues) => {
    try {
      await register({
        username: values.username,
        email: values.email,
        password: values.password,
        full_name: values.full_name,
        role: values.role,
      });
      message.success('注册成功！请登录');
      navigate('/login', { replace: true });
    } catch (error: any) {
      const errMsg = error?.response?.data?.detail || '注册失败，请重试';
      message.error(errMsg);
    }
  };

  return (
    <div className="auth-container">
      <div className="auth-wrapper">
        {/* 左侧插画区域 */}
        <div className="auth-illustration">
          <div className="illustration-content">
            <div className="illustration-bg">
              <div className="floating-shape shape-1" />
              <div className="floating-shape shape-2" />
              <div className="floating-shape shape-3" />
            </div>
            <div className="illustration-text">
              <Title level={2} className="illustration-title">
                加入我们
              </Title>
              <Text className="illustration-subtitle">
                开启你的社团之旅
              </Text>
              <div className="feature-list">
                <div className="feature-item">
                  <span className="feature-icon">🎉</span>
                  <span>加入感兴趣的社团</span>
                </div>
                <div className="feature-item">
                  <span className="feature-icon">🤝</span>
                  <span>结识志同道合的朋友</span>
                </div>
                <div className="feature-item">
                  <span className="feature-icon">💡</span>
                  <span>参与丰富多彩的活动</span>
                </div>
                <div className="feature-item">
                  <span className="feature-icon">🌟</span>
                  <span>积累学分提升自我</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 右侧注册表单区域 */}
        <div className="auth-form-section">
          <div className="auth-form-container">
            <div className="auth-header">
              <Title level={3} className="auth-title">
                创建账号
              </Title>
              <Text type="secondary" className="auth-subtitle">
                填写信息完成注册
              </Text>
            </div>

            <Form
              form={form}
              name="register"
              onFinish={onFinish}
              autoComplete="off"
              layout="vertical"
              size="large"
              className="auth-form"
            >
              <Form.Item
                name="username"
                rules={[
                  { required: true, message: '请输入用户名' },
                  { min: 2, message: '用户名至少2个字符' },
                  { pattern: /^[a-zA-Z0-9_]+$/, message: '用户名只能包含字母、数字和下划线' },
                ]}
              >
                <Input
                  prefix={<UserOutlined />}
                  placeholder="用户名"
                  className="auth-input"
                />
              </Form.Item>

              <Form.Item
                name="email"
                rules={[
                  { required: true, message: '请输入邮箱' },
                  { type: 'email', message: '请输入有效的邮箱地址' },
                ]}
              >
                <Input
                  prefix={<MailOutlined />}
                  placeholder="邮箱"
                  className="auth-input"
                />
              </Form.Item>

              <Form.Item
                name="full_name"
                rules={[
                  { required: true, message: '请输入姓名' },
                  { min: 2, message: '姓名至少2个字符' },
                ]}
              >
                <Input
                  prefix={<SmileOutlined />}
                  placeholder="真实姓名"
                  className="auth-input"
                />
              </Form.Item>

              <Form.Item
                name="password"
                rules={[
                  { required: true, message: '请输入密码' },
                  { min: 6, message: '密码至少6个字符' },
                  {
                    pattern: /^(?=.*[a-zA-Z])(?=.*\d)/,
                    message: '密码必须包含字母和数字',
                  },
                ]}
              >
                <Input.Password
                  prefix={<LockOutlined />}
                  placeholder="密码"
                  iconRender={(visible) =>
                    visible ? <EyeTwoTone /> : <EyeInvisibleOutlined />
                  }
                  className="auth-input"
                />
              </Form.Item>

              <Form.Item
                name="confirmPassword"
                dependencies={['password']}
                rules={[
                  { required: true, message: '请确认密码' },
                  ({ getFieldValue }) => ({
                    validator(_, value) {
                      if (!value || getFieldValue('password') === value) {
                        return Promise.resolve();
                      }
                      return Promise.reject(new Error('两次输入的密码不一致'));
                    },
                  }),
                ]}
              >
                <Input.Password
                  prefix={<LockOutlined />}
                  placeholder="确认密码"
                  iconRender={(visible) =>
                    visible ? <EyeTwoTone /> : <EyeInvisibleOutlined />
                  }
                  className="auth-input"
                />
              </Form.Item>

              <Form.Item
                name="role"
                rules={[{ required: true, message: '请选择角色' }]}
              >
                <Select
                  placeholder="选择角色"
                  className="auth-select"
                  options={[
                    { value: 'student', label: '普通用户' },
                    { value: 'president', label: '社长申请' },
                  ]}
                />
              </Form.Item>

              <Form.Item>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={loading}
                  block
                  className="login-button"
                >
                  注 册
                </Button>
              </Form.Item>
            </Form>

            <div className="auth-footer">
              <Text type="secondary">
                已有账号？
                <Link to="/login" className="register-link">
                  立即登录
                </Link>
              </Text>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Register;