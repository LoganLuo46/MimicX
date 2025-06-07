import { Navigate, createBrowserRouter, Outlet } from 'react-router-dom';
import React from 'react';
import AppLayout from '../layout/AppLayout';
import { Home } from '../pages/Home';
import { Login } from '../pages/Login';
import { Signup } from '../pages/Signup';
import { Profile } from '../pages/Profile';
import { EditProfile } from '../pages/EditProfile';
import { PostTweet } from '../pages/PostTweet';
import ProtectedRoute from './ProtectedRoute';
import { ReplyTweet } from '../pages/ReplyTweet';
import { RepliesPage } from '../pages/RepliesPage';
import FollowingListPage from '../pages/FollowingListPage';
import BlockedListPage from '../pages/BlockedListPage';
import SearchUsersPage from '../pages/SearchUsersPage';

const NotFound = () => <Navigate to="/login" replace />;

const router = createBrowserRouter([
  {
    element: <AppLayout />,
    children: [
      {
        path: 'login',
        element: <Login />
      },
      {
        path: 'signup',
        element: <Signup />
      },
      {
        element: <ProtectedRoute><Outlet /></ProtectedRoute>,
        children: [
          {
            path: 'home',
            element: <Home />
          },
          {
            path: 'post',
            element: <PostTweet />
          },
          {
            path: 'profile/me',
            element: <Profile />
          },
          {
            path: 'profile/:id',
            element: <Profile />
          },
          {
            path: 'profile/edit',
            element: <EditProfile />
          },
          {
            path: 'reply/:tweetId',
            element: <ReplyTweet />
          },
          {
            path: 'tweet/:tweetId/replies',
            element: <RepliesPage />
          },
          { path: 'following', element: <FollowingListPage/> },
          { path: 'blocked-users', element: <BlockedListPage/> },
          { path: 'search-users', element: <SearchUsersPage/> },
          {
            path: '*',
            element: <NotFound />
          }
        ]
      }
    ],
  },
  {
    path: '/',
    element: <Navigate to="/login" replace />,
  },
  {
    path: '*',
    element: <Navigate to="/login" replace />,
  },
]);

export default router; 