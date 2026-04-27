import React, { useState, useEffect } from 'react';
import {
  Card,
  Row,
  Col,
  Input,
  Tag,
  Button,
  Pagination,
  Typography,
  Avatar,
  Space,
  Empty,
  Spin,
  message,
  Badge,
  Rate,
} from 'antd';
import {
  SearchOutlined,
  PlusOutlined,
  TeamOutlined,
  UserOutlined,
  CheckCircleOutlined,
  ClockCircleOutlined,
} from '@ant-design/icons';
import { useNavigate } from 'react-router-dom';
import { getClubsApi } from '../../api/clubs';
import type { ClubItem } from '../../api/clubs';
import { useAuthStore } from '../../stores/authStore';
import './ClubList.css';

const { Title, Text } = Typography;

const CATEGORIES = ['全部', '学术科技', '体育竞技', '文艺艺术', '公益实践', '综合'];

const CATEGORY_COLORS: Record<string, string> = {
  '学术科技': '#667eea',
  '体育竞技': '#f093fb',
  '文艺艺术': '#4facfe',
  '公益实践': '#43e97b',
  '综合': '#fa709a',
};

// 模拟加入状态 - 后续对接真实API
const getJoinStatus = (clubId: string, userId?: string): 'none' | 'joined' | 'pending' => {
  if (!userId) return 'none';
  // 模拟：id以特定字符开头的为已加入
  if (clubId.startsWith('a')) return 'joined';
  if (clubId.startsWith('b')) return 'pending';
  return 'none';
};

// 模拟成员数和评分
const mockClubMeta: Record<string, { members: number; rating: number; level: string }> = {};

const getClubMeta = (clubId: string) => {
  if (!mockClubMeta[clubId]) {
    mockClubMeta[clubId] = {
      members: Math.floor(Math.random() * 80) + 10,
      rating: +(Math.random() * 2 + 3).toFixed(1),
      level: ['A', 'B', 'C', 'S'][Math.floor(Math.random() * 4)],
    };
  }
  return mockClubMeta[clubId];
};

const ClubList: React.FC = () => {
  const [clubs, setClubs] = useState<ClubItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchText, setSearchText] = useState('');
  const [activeCategory, setActiveCategory] = useState('全部');
  const [page, setPage] = useState(1);
  const [pageSize] = useState(12);
  const navigate = useNavigate();
  const { user } = useAuthStore();

  const fetchClubs = async () => {
    setLoading(true);
    try {
      const res = await getClubsApi();
      const data = res as unknown as ClubItem[];
      setClubs(data || []);
    } catch {
      message.error('获取社团列表失败');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchClubs();
  }, []);

  const filteredClubs = clubs.filter((club) => {
    const matchSearch =
      club.name.toLowerCase().includes(searchText.toLowerCase()) ||
      (club.description && club.description.toLowerCase().includes(searchText.toLowerCase()));
    const matchCategory = activeCategory === '全部' || club.category === activeCategory;
    return matchSearch && matchCategory;
  });

  const paginatedClubs = filteredClubs.slice((page - 1) * pageSize, page * pageSize);

  const renderJoinButton = (clubId: string) => {
    const status = getJoinStatus(clubId, user?.id);
    switch (status) {
      case 'joined':
        return (
          <Button size="small" className="join-status-btn joined" disabled>
            <CheckCircleOutlined /> 已加入
          </Button>
        );
      case 'pending':
        return (
          <Button size="small" className="join-status-btn pending" disabled>
            <ClockCircleOutlined /> 审核中
          </Button>
        );
      default:
        return (
          <Button
            size="small"
            type="primary"
            className="join-status-btn none"
            onClick={(e) => {
              e.stopPropagation();
              navigate(`/clubs/${clubId}`);
            }}
          >
            未加入
          </Button>
        );
    }
  };

  return (
    <div className="club-list-container">
      {/* 顶部标题栏 */}
      <div className="club-list-header">
        <div>
          <Title level={4} style={{ margin: 0 }}>
            社团管理
          </Title>
          <Text type="secondary">探索并加入你感兴趣的社团</Text>
        </div>
        {(user?.role === 'president' || user?.role === 'admin') && (
          <Button
            type="primary"
            icon={<PlusOutlined />}
            className="create-club-btn"
            onClick={() => navigate('/clubs/create')}
          >
            创建社团
          </Button>
        )}
      </div>

      {/* 搜索栏 */}
      <div className="club-search-bar">
        <Input
          prefix={<SearchOutlined />}
          placeholder="搜索社团名称或简介..."
          value={searchText}
          onChange={(e) => {
            setSearchText(e.target.value);
            setPage(1);
          }}
          className="search-input"
          allowClear
        />
      </div>

      {/* 分类筛选标签 */}
      <div className="category-tabs">
        <Space wrap>
          {CATEGORIES.map((cat) => (
            <Tag
              key={cat}
              className={`category-tag ${activeCategory === cat ? 'active' : ''}`}
              color={activeCategory === cat ? CATEGORY_COLORS[cat] || '#667eea' : undefined}
              onClick={() => {
                setActiveCategory(cat);
                setPage(1);
              }}
            >
              {cat}
            </Tag>
          ))}
        </Space>
      </div>

      {/* 社团卡片列表 */}
      <Spin spinning={loading}>
        {filteredClubs.length === 0 && !loading ? (
          <Empty description="暂无社团" style={{ marginTop: 60 }} />
        ) : (
          <>
            <Row gutter={[20, 20]} className="club-card-grid">
              {paginatedClubs.map((club) => {
                const meta = getClubMeta(club.id);
                const levelColor =
                  meta.level === 'S' ? '#f5222d' :
                  meta.level === 'A' ? '#fa8c16' :
                  meta.level === 'B' ? '#1890ff' : '#52c41a';
                return (
                  <Col xs={24} sm={12} md={8} lg={6} key={club.id}>
                    <Card
                      hoverable
                      className="club-card"
                      onClick={() => navigate(`/clubs/${club.id}`)}
                    >
                      {/* 右上角加入状态 */}
                      <div className="club-card-corner">
                        {renderJoinButton(club.id)}
                      </div>

                      <div className="club-card-top">
                        <Avatar
                          size={56}
                          src={club.logo || undefined}
                          icon={!club.logo ? <TeamOutlined /> : undefined}
                          className="club-avatar"
                          style={{ backgroundColor: CATEGORY_COLORS[club.category] || '#667eea' }}
                        />
                        <div className="club-card-info">
                          <Text strong className="club-name" ellipsis>
                            {club.name}
                          </Text>
                          <Space size={4}>
                            <Tag
                              color={CATEGORY_COLORS[club.category] || '#667eea'}
                              className="club-category-tag"
                            >
                              {club.category}
                            </Tag>
                            <Tag
                              color={levelColor}
                              className="club-level-tag"
                            >
                              {meta.level}级
                            </Tag>
                          </Space>
                        </div>
                      </div>

                      <div className="club-card-meta">
                        <Space size={16}>
                          <span className="meta-item">
                            <TeamOutlined /> <Text type="secondary">{meta.members}人</Text>
                          </span>
                          <span className="meta-item">
                            <Rate disabled value={Math.round(meta.rating / 2)} count={3} style={{ fontSize: 12 }} />
                            <Text type="secondary" style={{ marginLeft: 4 }}>{meta.rating}</Text>
                          </span>
                        </Space>
                      </div>

                      <div className="club-desc-text">
                        <Text type="secondary" ellipsis>
                          {club.description || '暂无简介'}
                        </Text>
                      </div>
                    </Card>
                  </Col>
                );
              })}
            </Row>

            <div className="pagination-wrapper">
              <Pagination
                current={page}
                pageSize={pageSize}
                total={filteredClubs.length}
                onChange={setPage}
                showSizeChanger={false}
                showTotal={(total) => `共 ${total} 个社团`}
              />
            </div>
          </>
        )}
      </Spin>
    </div>
  );
};

export default ClubList;