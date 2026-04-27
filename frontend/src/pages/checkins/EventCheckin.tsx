import React, { useState, useEffect, useRef, useCallback } from 'react';
import {
  Card,
  Tabs,
  Tag,
  Button,
  Typography,
  Progress,
  Space,
  Input,
  message,
  Avatar,
  List,
  Badge,
  Statistic,
  Row,
  Col,
  Spin,
  Empty,
  Result,
} from 'antd';
import {
  QrcodeOutlined,
  KeyOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
  CloseCircleOutlined,
  UserOutlined,
  ThunderboltOutlined,
  ReloadOutlined,
  SoundOutlined,
} from '@ant-design/icons';
import { useParams, useNavigate } from 'react-router-dom';
import { QRCodeCanvas as QRCode } from 'qrcode.react';
import {
  getCheckinQRCodeApi,
  checkinByQRCodeApi,
  checkinByCodeApi,
  getMyCheckinsApi,
} from '../../api/checkins';
import { useAuthStore } from '../../stores/authStore';
import './EventCheckin.css';

const { Title, Text } = Typography;

interface CheckinUser {
  user_name: string;
  checkin_time: string;
  total_checkins: number;
}

const EventCheckin: React.FC = () => {
  const { eventId } = useParams<{ eventId: string }>();
  const navigate = useNavigate();
  const { user } = useAuthStore();

  // 活动信息
  const [eventInfo, setEventInfo] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [checkinCount, setCheckinCount] = useState(0);
  const [maxParticipants, setMaxParticipants] = useState(0);

  // 二维码
  const [qrCodeData, setQrCodeData] = useState('');
  const [checkinCode, setCheckinCode] = useState('');
  const [qrRefreshCountdown, setQrRefreshCountdown] = useState(30);
  const qrTimerRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const countdownRef = useRef<ReturnType<typeof setInterval> | null>(null);

  // 签到码输入
  const [codeInput, setCodeInput] = useState('');
  const [codeSubmitting, setCodeSubmitting] = useState(false);
  const codeInputRef = useRef<HTMLInputElement>(null);

  // WebSocket
  const [wsConnected, setWsConnected] = useState(false);
  const [realtimeUsers, setRealtimeUsers] = useState<CheckinUser[]>([]);
  const wsRef = useRef<WebSocket | null>(null);
  const wsReconnectRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  // 我的签到
  const [myCheckin, setMyCheckin] = useState<any>(null);
  const [myPoints, setMyPoints] = useState(0);

  // 彩带效果
  const [showConfetti, setShowConfetti] = useState(false);
  const prevThresholdRef = useRef(0);

  // 获取活动签到信息
  const fetchCheckinInfo = useCallback(async () => {
    if (!eventId) return;
    try {
      const res = await getCheckinQRCodeApi(eventId);
      const data = res as unknown as {
        event_id: string;
        event_title: string;
        checkin_code: string;
        checkin_count: number;
        max_participants: number;
      };
      setEventInfo(data);
      setCheckinCount(data.checkin_count);
      setMaxParticipants(data.max_participants);
      setCheckinCode(data.checkin_code);
      // 二维码数据：event_id + checkin_code
      setQrCodeData(JSON.stringify({ event_id: data.event_id, code: data.checkin_code }));
    } catch {
      // 如果获取失败，可能是普通用户，尝试获取活动信息
      setEventInfo({ event_id: eventId, event_title: '活动签到', checkin_code: '' });
    } finally {
      setLoading(false);
    }
  }, [eventId]);

  // 获取我的签到记录
  const fetchMyCheckin = useCallback(async () => {
    try {
      const res = await getMyCheckinsApi({ limit: 10 });
      const data = res as unknown as { total: number; checkins: any[] };
      const found = data.checkins.find((c: any) => c.event_id === eventId);
      if (found) {
        setMyCheckin(found);
        setMyPoints(5); // 模拟积分
      }
    } catch {
      // 忽略
    }
  }, [eventId]);

  // 二维码自动刷新
  const startQRRefresh = useCallback(() => {
    setQrRefreshCountdown(30);
    if (countdownRef.current) clearInterval(countdownRef.current);
    countdownRef.current = setInterval(() => {
      setQrRefreshCountdown((prev) => {
        if (prev <= 1) {
          // 刷新二维码
          fetchCheckinInfo();
          return 30;
        }
        return prev - 1;
      });
    }, 1000);
  }, [fetchCheckinInfo]);

  // WebSocket连接
  const connectWebSocket = useCallback(() => {
    if (!eventId) return;
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//localhost:8000/api/v1/ws/checkin/${eventId}`;

    try {
      const ws = new WebSocket(wsUrl);
      wsRef.current = ws;

      ws.onopen = () => {
        setWsConnected(true);
        if (wsReconnectRef.current) {
          clearTimeout(wsReconnectRef.current);
          wsReconnectRef.current = null;
        }
      };

      ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (data.type === 'init') {
            setCheckinCount(data.total_checkins || 0);
            setMaxParticipants(data.max_participants || 0);
          } else if (data.type === 'new_checkin') {
            setCheckinCount(data.total_checkins);
            setRealtimeUsers((prev) => {
              const newUsers = [
                {
                  user_name: data.user_name,
                  checkin_time: data.checkin_time,
                  total_checkins: data.total_checkins,
                },
                ...prev,
              ].slice(0, 20); // 保留最近20条

              // 彩带效果：达到阈值时触发
              const thresholds = [10, 20, 30, 50, 100];
              for (const t of thresholds) {
                if (data.total_checkins >= t && prevThresholdRef.current < t) {
                  setShowConfetti(true);
                  setTimeout(() => setShowConfetti(false), 3000);
                  prevThresholdRef.current = t;
                }
              }

              return newUsers;
            });
          }
        } catch {
          // 忽略
        }
      };

      ws.onclose = () => {
        setWsConnected(false);
        // 自动重连
        wsReconnectRef.current = setTimeout(() => {
          connectWebSocket();
        }, 3000);
      };

      ws.onerror = () => {
        ws.close();
      };
    } catch {
      setWsConnected(false);
    }
  }, [eventId]);

  // 初始化
  useEffect(() => {
    fetchCheckinInfo();
    fetchMyCheckin();
    connectWebSocket();
    startQRRefresh();

    return () => {
      if (qrTimerRef.current) clearInterval(qrTimerRef.current);
      if (countdownRef.current) clearInterval(countdownRef.current);
      if (wsRef.current) wsRef.current.close();
      if (wsReconnectRef.current) clearTimeout(wsReconnectRef.current);
    };
  }, [fetchCheckinInfo, fetchMyCheckin, connectWebSocket, startQRRefresh]);

  // 二维码签到（模拟扫描）
  const handleQRCheckin = async () => {
    if (!eventId || !qrCodeData) return;
    try {
      // 震动反馈
      if (navigator.vibrate) {
        navigator.vibrate(200);
      }
      const res = await checkinByQRCodeApi(eventId, qrCodeData);
      const data = res as unknown as { success: boolean; message: string; checkin_time: string };
      if (data.success) {
        message.success({
          content: '✅ 签到成功！',
          icon: <CheckCircleOutlined style={{ color: '#52c41a' }} />,
        });
        setMyCheckin({ checkin_time: data.checkin_time });
        setMyPoints(5);
        fetchMyCheckin();
      }
    } catch (err: any) {
      const detail = err?.response?.data?.detail || '签到失败';
      message.error(detail);
    }
  };

  // 签到码签到
  const handleCodeCheckin = async () => {
    if (!eventId || !codeInput) return;
    setCodeSubmitting(true);
    try {
      const res = await checkinByCodeApi(eventId, codeInput);
      const data = res as unknown as { success: boolean; message: string; checkin_time: string };
      if (data.success) {
        message.success({
          content: '✅ 签到成功！',
          icon: <CheckCircleOutlined style={{ color: '#52c41a' }} />,
        });
        setMyCheckin({ checkin_time: data.checkin_time });
        setMyPoints(5);
        setCodeInput('');
        fetchMyCheckin();
      }
    } catch (err: any) {
      const detail = err?.response?.data?.detail || '签到失败';
      message.error(detail);
    } finally {
      setCodeSubmitting(false);
    }
  };

  // 获取活动状态
  const getEventStatus = () => {
    if (!eventInfo) return { text: '未知', color: 'default' };
    const now = new Date();
    // 模拟状态判断
    return { text: '进行中', color: 'green' };
  };

  const status = getEventStatus();
  const progressPercent = maxParticipants > 0 ? Math.round((checkinCount / maxParticipants) * 100) : 0;

  if (loading) {
    return (
      <div className="checkin-loading">
        <Spin size="large" />
      </div>
    );
  }

  return (
    <div className="event-checkin-container">
      {/* 彩带效果 */}
      {showConfetti && <div className="confetti-effect" />}

      {/* 活动信息卡片 */}
      <Card className="event-info-card">
        <div className="event-info-header">
          <div className="event-info-left">
            <Title level={4} style={{ margin: 0 }}>
              {eventInfo?.event_title || '活动签到'}
            </Title>
            <Space style={{ marginTop: 8 }}>
              <Tag color={status.color}>{status.text}</Tag>
              <Badge status={wsConnected ? 'success' : 'error'} text={wsConnected ? '实时连接' : '连接断开'} />
            </Space>
          </div>
          <Button icon={<ReloadOutlined />} onClick={fetchCheckinInfo}>
            刷新
          </Button>
        </div>

        <Row gutter={[16, 16]} style={{ marginTop: 16 }}>
          <Col span={12}>
            <Statistic
              title="签到人数"
              value={checkinCount}
              suffix={maxParticipants > 0 ? `/ ${maxParticipants}` : ''}
              valueStyle={{ color: '#667eea' }}
            />
          </Col>
          <Col span={12}>
            <Statistic
              title="签到进度"
              value={progressPercent}
              suffix="%"
              prefix={<ThunderboltOutlined />}
              valueStyle={{ color: progressPercent >= 80 ? '#52c41a' : '#667eea' }}
            />
          </Col>
        </Row>

        <Progress
          percent={progressPercent}
          strokeColor={{
            '0%': '#667eea',
            '100%': '#764ba2',
          }}
          style={{ marginTop: 12 }}
        />
      </Card>

      {/* 签到方式Tab */}
      <Card className="checkin-tabs-card">
        <Tabs
          defaultActiveKey="qrcode"
          items={[
            {
              key: 'qrcode',
              label: (
                <span>
                  <QrcodeOutlined /> 二维码签到
                </span>
              ),
              children: (
                <div className="qrcode-section">
                  <div className="qrcode-wrapper">
                    {qrCodeData ? (
                      <QRCode
                        value={qrCodeData}
                        size={220}
                        level="H"
                        includeMargin
                        className="qrcode-canvas"
                      />
                    ) : (
                      <div className="qrcode-placeholder">
                        <QrcodeOutlined style={{ fontSize: 64, color: '#d9d9d9' }} />
                        <Text type="secondary">暂无二维码</Text>
                      </div>
                    )}
                  </div>

                  <div className="qrcode-info">
                    <Space direction="vertical" align="center" size={8}>
                      <Text type="secondary">
                        签到码：<Text code strong style={{ fontSize: 18, letterSpacing: 4 }}>
                          {checkinCode || '------'}
                        </Text>
                      </Text>
                      <Text type="secondary">
                        二维码自动刷新：
                        <Text strong style={{ color: '#667eea' }}>
                          {qrRefreshCountdown}s
                        </Text>
                      </Text>
                    </Space>
                  </div>

                  <div className="qrcode-actions">
                    <Space>
                      <Button
                        type="primary"
                        icon={<CheckCircleOutlined />}
                        onClick={handleQRCheckin}
                        className="checkin-btn"
                        disabled={!!myCheckin}
                      >
                        {myCheckin ? '已签到' : '模拟扫码签到'}
                      </Button>
                      <Button
                        icon={<ReloadOutlined />}
                        onClick={() => {
                          fetchCheckinInfo();
                          setQrRefreshCountdown(30);
                        }}
                      >
                        刷新二维码
                      </Button>
                    </Space>
                  </div>
                </div>
              ),
            },
            {
              key: 'code',
              label: (
                <span>
                  <KeyOutlined /> 签到码签到
                </span>
              ),
              children: (
                <div className="code-checkin-section">
                  <div className="code-input-wrapper">
                    <Title level={5}>输入签到码</Title>
                    <Input
                      ref={codeInputRef as any}
                      value={codeInput}
                      onChange={(e) => setCodeInput(e.target.value.toUpperCase())}
                      onPressEnter={handleCodeCheckin}
                      placeholder="请输入6位签到码"
                      maxLength={6}
                      className="code-input"
                      size="large"
                      prefix={<KeyOutlined />}
                      autoFocus
                      disabled={!!myCheckin}
                    />
                    <Button
                      type="primary"
                      onClick={handleCodeCheckin}
                      loading={codeSubmitting}
                      disabled={!codeInput || !!myCheckin}
                      className="checkin-btn"
                      block
                      size="large"
                    >
                      {myCheckin ? '已签到' : '验证签到'}
                    </Button>
                  </div>

                  <div className="code-tips">
                    <Text type="secondary">
                      <CloseCircleOutlined /> 签到码错误
                    </Text>
                    <Text type="secondary">
                      <CheckCircleOutlined /> 已签到
                    </Text>
                    <Text type="secondary">
                      <ClockCircleOutlined /> 活动未开始
                    </Text>
                  </div>
                </div>
              ),
            },
          ]}
        />
      </Card>

      {/* 实时签到动态 */}
      <Card
        className="realtime-card"
        title={
          <Space>
            <Badge status={wsConnected ? 'success' : 'error'} />
            <span>实时签到动态</span>
            {wsConnected && <Tag color="green">已连接</Tag>}
          </Space>
        }
      >
        {realtimeUsers.length === 0 ? (
          <Empty description="暂无签到记录" image={Empty.PRESENTED_IMAGE_SIMPLE} />
        ) : (
          <List
            className="realtime-list"
            dataSource={realtimeUsers}
            renderItem={(item, index) => (
              <List.Item className={`realtime-item ${index === 0 ? 'latest' : ''}`}>
                <List.Item.Meta
                  avatar={
                    <Avatar
                      icon={<UserOutlined />}
                      style={{ backgroundColor: index === 0 ? '#667eea' : '#d9d9d9' }}
                    />
                  }
                  title={
                    <Space>
                      <Text strong>{item.user_name}</Text>
                      {index === 0 && <Tag color="green">刚刚签到</Tag>}
                    </Space>
                  }
                  description={
                    <Text type="secondary">
                      {new Date(item.checkin_time).toLocaleTimeString('zh-CN')}
                    </Text>
                  }
                />
              </List.Item>
            )}
          />
        )}
      </Card>

      {/* 我的签到记录 */}
      {myCheckin && (
        <Card className="my-checkin-card">
          <Result
            icon={<CheckCircleOutlined style={{ color: '#52c41a' }} />}
            title="签到成功"
            subTitle={
              <Space direction="vertical">
                <Text>签到时间：{new Date(myCheckin.checkin_time).toLocaleString('zh-CN')}</Text>
                <Text>
                  获得积分：<Text strong style={{ color: '#f5222d' }}>+{myPoints}</Text>
                </Text>
              </Space>
            }
            extra={
              <Button type="primary" onClick={() => navigate('/checkins/history')}>
                查看签到历史
              </Button>
            }
          />
        </Card>
      )}
    </div>
  );
};

export default EventCheckin;