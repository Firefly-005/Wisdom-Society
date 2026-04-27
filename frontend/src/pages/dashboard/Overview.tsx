import React from 'react';
import { Typography, Card, Row, Col, Statistic } from 'antd';
import {
  TeamOutlined,
  FlagOutlined,
  CalendarOutlined,
  CheckCircleOutlined,
} from '@ant-design/icons';

const { Title } = Typography;

const Overview: React.FC = () => {
  return (
    <div style={{ padding: 24 }}>
      <Title level={4} style={{ marginBottom: 24 }}>
        数据概览
      </Title>
      <Row gutter={[16, 16]}>
        <Col xs={12} sm={12} md={6}>
          <Card hoverable>
            <Statistic
              title="总用户数"
              value={0}
              prefix={<TeamOutlined style={{ color: '#667eea' }} />}
            />
          </Card>
        </Col>
        <Col xs={12} sm={12} md={6}>
          <Card hoverable>
            <Statistic
              title="社团总数"
              value={0}
              prefix={<FlagOutlined style={{ color: '#764ba2' }} />}
            />
          </Card>
        </Col>
        <Col xs={12} sm={12} md={6}>
          <Card hoverable>
            <Statistic
              title="活动总数"
              value={0}
              prefix={<CalendarOutlined style={{ color: '#f093fb' }} />}
            />
          </Card>
        </Col>
        <Col xs={12} sm={12} md={6}>
          <Card hoverable>
            <Statistic
              title="签到总数"
              value={0}
              prefix={<CheckCircleOutlined style={{ color: '#4facfe' }} />}
            />
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Overview;