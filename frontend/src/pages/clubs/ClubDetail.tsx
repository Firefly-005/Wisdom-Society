import React, { useState, useEffect, useRef } from 'react';
import {
  Card,
  Tabs,
  Tag,
  Button,
  Descriptions,
  Avatar,
  Typography,
  Spin,
  message,
  Progress,
  Row,
  Col,
  Space,
  List,
  Empty,
  Rate,
} from 'antd';
import {
  EditOutlined,
  TeamOutlined,
  CalendarOutlined,
  UserOutlined,
  TrophyOutlined,
  DollarOutlined,
  SettingOutlined,
  ArrowLeftOutlined,
  StarOutlined,
} from '@ant-design/icons';
import { useParams, useNavigate } from 'react-router-dom';
import { getClubApi } from '../../api/clubs';
import type { ClubItem } from '../../api/clubs';
import { useAuthStore } from '../../stores/authStore';
import './ClubDetail.css';

const { Title, Text } = Typography;

// 模拟数据 - 后续对接真实API
const mockActivities = [
  { id: '1', title: 'Python编程入门讲座', time: '2026-04-30 14:00', location: '教学楼A101', signed: 35, max: 50 },
  { id: '2', title: '算法竞赛经验分享会', time: '2026-05-04 15:00', location: '图书馆报告厅', signed: 60, max: 100 },
];

const mockMembers = [
  { id: '1', name: '张伟', role: '社长', avatar: '' },
  { id: '2', name: '李萍', role: '副社长', avatar: '' },
  { id: '3', name: '王强', role: '部长', avatar: '' },
  { id: '4', name: '赵丽', role: '普通成员', avatar: '' },
  { id: '5', name: '孙明', role: '普通成员', avatar: '' },
];

// 雷达图组件（纯CSS实现）
const RadarChart: React.FC<{ scores: { label: string; value: number }[] }> = ({ scores }) => {
  const size = 200;
  const center = size / 2;
  const radius = 80;
  const angleStep = (Math.PI * 2) / scores.length;

  const points = scores.map((s, i) => {
    const angle = angleStep * i - Math.PI / 2;
    const r = (s.value / 100) * radius;
    return {
      x: center + r * Math.cos(angle),
      y: center + r * Math.sin(angle),
      labelX: center + (radius + 20) * Math.cos(angle),
      labelY: center + (radius + 20) * Math.sin(angle),
    };
  });

  const polygonPoints = points.map((p) => `${p.x},${p.y}`).join(' ');

  return (
    <svg width={size} height={size} className="radar-chart">
      {/* 背景网格 */}
      {[0.25, 0.5, 0.75, 1].map((scale) => {
        const gridPoints = scores
          .map((_, i) => {
            const angle = angleStep * i - Math.PI / 2;
            const r = scale * radius;
            return `${center + r * Math.cos(angle)},${center + r * Math.sin(angle)}`;
          })
          .join(' ');
        return (
          <polygon
            key={scale}
            points={gridPoints}
            fill="none"
            stroke="#f0f0f0"
            strokeWidth={1}
          />
        );
      })}

      {/* 轴线 */}
      {scores.map((_, i) => {
        const angle = angleStep * i - Math.PI / 2;
        return (
          <line
            key={i}
            x1={center}
            y1={center}
            x2={center + radius * Math.cos(angle)}
            y2={center + radius * Math.sin(angle)}
            stroke="#f0f0f0"
            strokeWidth={1}
          />
        );
      })}

      {/* 数据多边形 */}
      <polygon
        points={polygonPoints}
        fill="rgba(102, 126, 234, 0.2)"
        stroke="#667eea"
        strokeWidth={2}
      />

      {/* 数据点 */}
      {points.map((p, i) => (
        <circle key={i} cx={p.x} cy={p.y} r={4} fill="#667eea" />
      ))}

      {/* 标签 */}
      {scores.map((s, i) => {
        const angle = angleStep * i - Math.PI / 2;
        const lx = center + (radius + 28) * Math.cos(angle);
        const ly = center + (radius + 28) * Math.sin(angle);
        return (
          <text
            key={i}
            x={lx}
            y={ly}
            textAnchor="middle"
            dominantBaseline="middle"
            fontSize={11}
            fill="#666"
          >
            {s.label}
          </text>
        );
      })}
    </svg>
  );
};

const ClubDetail: React.FC = () => {
  const { clubId } = useParams<{ clubId: string }>();
  const [club, setClub] = useState<ClubItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [activeTab, setActiveTab] = useState('activities');
  const navigate = useNavigate();
  const { user } = useAuthStore();

  const isPresident = user?.id === club?.president_id;
  const isAdmin = user?.role === 'admin';

  // 模拟评分数据
  const radarScores = [
    { label: '活跃度', value: 85 },
    { label: '规模', value: 70 },
    { label: '影响力', value: 90 },
    { label: '组织力', value: 75 },
    { label: '创新力', value: 80 },
  ];

  const totalScore = 4.8;
  const level = 'S';

  useEffect(() => {
    const fetchClub = async () => {
      if (!clubId) return;
      setLoading(true);
      try {
        const res = await getClubApi(clubId);
        setClub(res as unknown as ClubItem);
      } catch {
        message.error('获取社团详情失败');
      } finally {
        setLoading(false);
      }
    };
    fetchClub();
  }, [clubId]);

  if (loading) {
    return (
      <div className="club-detail-loading">
        <Spin size="large" />
      </div>
    );
  }

  if (!club) {
    return (
      <div className="club-detail-loading">
        <Empty description="社团不存在" />
        <Button onClick={() => navigate('/clubs')}>返回列表</Button>
      </div>
    );
  }

  const getRoleColor = (role: string) => {
    switch (role) {
      case '社长': return 'gold';
      case '副社长': return 'blue';
      case '部长': return 'purple';
      default: return 'default';
    }
  };

  const tabItems = [
    {
      key: 'activities',
      label: (
        <span>
          <CalendarOutlined /> 活动列表
        </span>
      ),
      children: (
        <div className="tab-content">
          {mockActivities.length === 0 ? (
            <Empty description="暂无活动" />
          ) : (
            <List
              dataSource={mockActivities}
              renderItem={(item) => (
                <List.Item
                  className="activity-item"
                  actions={[
                    <Button type="link" key="detail" onClick={() => navigate(`/events/${item.id}`)}>
                      查看
                    </Button>,
                  ]}
                >
                  <List.Item.Meta
                    title={<Text strong>{item.title}</Text>}
                    description={
                      <Space direction="vertical" size={2}>
                        <Text type="secondary">
                          <CalendarOutlined /> {item.time}
                        </Text>
                        <Text type="secondary">
                          <TeamOutlined /> {item.location}
                        </Text>
                        <div className="signup-progress">
                          <Text type="secondary" style={{ fontSize: 12 }}>
                            签到进度: {item.signed}/{item.max}
                          </Text>
                          <Progress
                            percent={Math.round((item.signed / item.max) * 100)}
                            size="small"
                            strokeColor="#667eea"
                            showInfo={false}
                          />
                        </div>
                      </Space>
                    }
                  />
                </List.Item>
              )}
            />
          )}
        </div>
      ),
    },
    {
      key: 'members',
      label: (
        <span>
          <TeamOutlined /> 成员列表
        </span>
      ),
      children: (
        <div className="tab-content">
          <List
            dataSource={mockMembers}
            renderItem={(item) => (
              <List.Item>
                <List.Item.Meta
                  avatar={
                    <Avatar icon={<UserOutlined />} style={{ backgroundColor: '#667eea' }} />
                  }
                  title={item.name}
                  description={
                    <Tag color={getRoleColor(item.role)}>
                      {item.role}
                    </Tag>
                  }
                />
              </List.Item>
            )}
          />
        </div>
      ),
    },
    {
      key: 'intro',
      label: (
        <span>
          <TrophyOutlined /> 社团介绍
        </span>
      ),
      children: (
        <div className="tab-content">
          <Descriptions column={1} bordered size="small">
            <Descriptions.Item label="社团名称">{club.name}</Descriptions.Item>
            <Descriptions.Item label="分类">
              <Tag color="#667eea">{club.category}</Tag>
            </Descriptions.Item>
            <Descriptions.Item label="简介">
              {club.description || '暂无简介'}
            </Descriptions.Item>
            <Descriptions.Item label="创建时间">
              {club.created_at ? new Date(club.created_at).toLocaleDateString('zh-CN') : '-'}
            </Descriptions.Item>
          </Descriptions>
        </div>
      ),
    },
  ];

  // 社长/管理员可见财务概况
  if (isPresident || isAdmin) {
    tabItems.push({
      key: 'finance',
      label: (
        <span>
          <DollarOutlined /> 财务概况
        </span>
      ),
      children: (
        <div className="tab-content">
          <Empty description="财务数据加载中..." />
        </div>
      ),
    });
  }

  return (
    <div className="club-detail-container">
      {/* 返回按钮 */}
      <Button
        type="text"
        icon={<ArrowLeftOutlined />}
        onClick={() => navigate('/clubs')}
        className="back-btn"
      >
        返回列表
      </Button>

      {/* 封面区域 */}
      <div className="club-cover-section">
        <div className="club-cover-bg" />
        <div className="club-cover-content">
          <Avatar
            size={80}
            src={club.logo || undefined}
            icon={!club.logo ? <TeamOutlined /> : undefined}
            className="club-detail-avatar"
            style={{ backgroundColor: '#667eea' }}
          />
          <div className="club-detail-info">
            <Title level={3} className="club-detail-name">
              {club.name}
            </Title>
            <Space>
              <Tag color="#667eea">{club.category}</Tag>
              <Text style={{ color: 'rgba(255,255,255,0.8)' }}>
                <TeamOutlined /> {mockMembers.length}人
              </Text>
            </Space>
          </div>
        </div>
      </div>

      {/* 社长操作按钮 */}
      {(isPresident || isAdmin) && (
        <div className="president-actions">
          <Space wrap>
            <Button icon={<EditOutlined />} onClick={() => navigate(`/clubs/edit/${clubId}`)}>
              编辑社团
            </Button>
            <Button icon={<CalendarOutlined />} onClick={() => navigate(`/events/create?clubId=${clubId}`)}>
              发布活动
            </Button>
            <Button icon={<TeamOutlined />} onClick={() => navigate(`/governance/recruit?clubId=${clubId}`)}>
              招新管理
            </Button>
            <Button icon={<SettingOutlined />} onClick={() => navigate(`/governance/election?clubId=${clubId}`)}>
              换届管理
            </Button>
          </Space>
        </div>
      )}

      {/* 评分面板 - 含雷达图 */}
      <Card className="score-panel">
        <Row gutter={[24, 24]} align="middle">
          <Col xs={24} sm={8} className="score-main">
            <div className="score-circle">
              <Text className="score-number">{totalScore}</Text>
              <Text className="score-label">综合评分</Text>
            </div>
            <Tag color={level === 'S' ? 'red' : level === 'A' ? 'orange' : 'blue'} className="score-level-tag">
              <StarOutlined /> {level}级社团
            </Tag>
            <div className="score-stars">
              <Rate disabled value={Math.round(totalScore)} allowHalf />
            </div>
          </Col>
          <Col xs={24} sm={8}>
            <div className="radar-wrapper">
              <RadarChart scores={radarScores} />
            </div>
          </Col>
          <Col xs={24} sm={8}>
            <div className="score-details">
              {radarScores.map((s) => (
                <div key={s.label} className="score-detail-item">
                  <Text type="secondary" style={{ fontSize: 12 }}>{s.label}</Text>
                  <Progress
                    percent={s.value}
                    size="small"
                    strokeColor={
                      s.value >= 80 ? '#52c41a' :
                      s.value >= 60 ? '#667eea' :
                      s.value >= 40 ? '#fa8c16' : '#f5222d'
                    }
                    showInfo={false}
                  />
                  <Text style={{ fontSize: 12, width: 30, textAlign: 'right' }}>{s.value}</Text>
                </div>
              ))}
            </div>
          </Col>
        </Row>
      </Card>

      {/* Tab切换 */}
      <Card className="detail-tabs-card">
        <Tabs activeKey={activeTab} onChange={setActiveTab} items={tabItems} />
      </Card>
    </div>
  );
};

export default ClubDetail;