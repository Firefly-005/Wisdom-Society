import React, { useState } from 'react';
import {
  Form,
  Input,
  Button,
  Checkbox,
  Typography,
  Space,
  Divider,
  message,
} from 'antd';
import {
  UserOutlined,
  LockOutlined,
  EyeInvisibleOutlined,
  EyeTwoTone,
  WechatOutlined,
  QqOutlined,
} from '@ant-design/icons';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../../stores/authStore';
import './Auth.css';

const { Title, Text } = Typography;

interface LoginFormValues {
  username: string;
  password: string;
  remember: boolean;
}

const Login: React.FC = () => {
  const [form] = Form.useForm<LoginFormValues>();
  const navigate = useNavigate();
  const { login, loading } = useAuthStore();

  const onFinish = async (values: LoginFormValues) => {
    try {
      await login({
        username: values.username,
        password: values.password,
      });
      message.success('登录成功！');
      navigate('/dashboard', { replace: true });
    } catch (error: any) {
      const errMsg = error?.response?.data?.detail || '登录失败，请重试';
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
                社团管理系统
              </Title>
              <Text className="illustration-subtitle">
                连接每一个热爱社团的你
              </Text>
              <div className="feature-list">
                <div className="feature-item">
                  <span className="feature-icon">🎯</span>
                  <span>发现精彩社团活动</span>
                </div>
                <div className="feature-item">
                  <span className="feature-icon">📋</span>
                  <span>一键签到参与活动</span>
                </div>
                <div className="feature-item">
                  <span className="feature-icon">🏆</span>
                  <span>积分抽奖乐趣多</span>
                </div>
                <div className="feature-item">
                  <span className="feature-icon">📊</span>
                  <span>数据看板洞察全局</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* 右侧登录表单区域 */}
        <div className="auth-form-section">
          <div className="auth-form-container">
            <div className="auth-header">
              <Title level={3} className="auth-title">
                欢迎回来
              </Title>
              <Text type="secondary" className="auth-subtitle">
                请登录您的账号继续使用
              </Text>
            </div>

            <Form
              form={form}
              name="login"
              onFinish={onFinish}
              autoComplete="off"
              layout="vertical"
              size="large"
              className="auth-form"
              initialValues={{ remember: true }}
            >
              <Form.Item
                name="username"
                rules={[
                  { required: true, message: '请输入用户名' },
                  { min: 2, message: '用户名至少2个字符' },
                ]}
              >
                <Input
                  prefix={<UserOutlined />}
                  placeholder="用户名"
                  className="auth-input"
                />
              </Form.Item>

              <Form.Item
                name="password"
                rules={[
                  { required: true, message: '请输入密码' },
                  { min: 6, message: '密码至少6个字符' },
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

              <Form.Item>
                <div className="auth-options">
                  <Form.Item name="remember" valuePropName="checked" noStyle>
                    <Checkbox className="remember-checkbox">记住我</Checkbox>
                  </Form.Item>
                  <Link to="/forgot-password" className="forgot-link">
                    忘记密码？
                  </Link>
                </div>
              </Form.Item>

              <Form.Item>
                <Button
                  type="primary"
                  htmlType="submit"
                  loading={loading}
                  block
                  className="login-button"
                >
                  登 录
                </Button>
              </Form.Item>
            </Form>

            <div className="auth-footer">
              <Text type="secondary">
                还没有账号？
                <Link to="/register" className="register-link">
                  立即注册
                </Link>
              </Text>
            </div>

            <Divider plain className="auth-divider">
              <Text type="secondary" style={{ fontSize: 12 }}>
                第三方登录
              </Text>
            </Divider>

            <div className="social-login">
              <Button
                icon={<WechatOutlined />}
                className="social-btn wechat-btn"
                disabled
              >
                微信
              </Button>
              <Button
                icon={<QqOutlined />}
                className="social-btn qq-btn"
                disabled
              >
                企业微信
              </Button>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Login;