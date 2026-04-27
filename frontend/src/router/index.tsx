import React, { lazy } from 'react';
import { createBrowserRouter, Navigate } from 'react-router-dom';
import AuthGuard from './AuthGuard';
import MainLayout from '../layouts/MainLayout';
import Login from '../pages/auth/Login';
import Register from '../pages/auth/Register';
import Overview from '../pages/dashboard/Overview';

// 社团管理 - 懒加载
const ClubList = lazy(() => import('../pages/clubs/ClubList'));
const ClubDetail = lazy(() => import('../pages/clubs/ClubDetail'));
const ClubForm = lazy(() => import('../pages/clubs/ClubForm'));

// 签到管理 - 懒加载
const EventCheckin = lazy(() => import('../pages/checkins/EventCheckin'));

const router = createBrowserRouter([
  {
    path: '/login',
    element: <Login />,
  },
  {
    path: '/register',
    element: <Register />,
  },
  {
    path: '/',
    element: (
      <AuthGuard>
        <MainLayout />
      </AuthGuard>
    ),
    children: [
      {
        index: true,
        element: <Navigate to="/dashboard" replace />,
      },
      {
        path: 'dashboard',
        element: <Overview />,
      },
      {
        path: 'clubs',
        element: <ClubList />,
      },
      {
        path: 'clubs/create',
        element: <ClubForm />,
      },
      {
        path: 'clubs/edit/:clubId',
        element: <ClubForm />,
      },
      {
        path: 'clubs/:clubId',
        element: <ClubDetail />,
      },
      {
        path: 'events',
        element: <div style={{ padding: 24 }}>活动管理 - 开发中</div>,
      },
      {
        path: 'checkins',
        element: <EventCheckin />,
      },
      {
        path: 'checkins/event/:eventId',
        element: <EventCheckin />,
      },
      {
        path: 'governance',
        element: <div style={{ padding: 24 }}>招新治理 - 开发中</div>,
      },
      {
        path: 'lottery',
        element: <div style={{ padding: 24 }}>抽奖积分 - 开发中</div>,
      },
      {
        path: 'recommend',
        element: <div style={{ padding: 24 }}>智能推荐 - 开发中</div>,
      },
      {
        path: 'conflict',
        element: <div style={{ padding: 24 }}>冲突检测 - 开发中</div>,
      },
    ],
  },
  {
    path: '/403',
    element: <div style={{ padding: 48, textAlign: 'center' }}>403 - 权限不足</div>,
  },
  {
    path: '*',
    element: <div style={{ padding: 48, textAlign: 'center' }}>404 - 页面不存在</div>,
  },
]);

export default router;