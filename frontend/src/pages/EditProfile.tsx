import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useForm } from 'react-hook-form';
import { fetchCurrentUserProfile, updateProfile } from '../services/userAPI';
import type { User } from '../services/userAPI';

interface EditProfileForm {
  username: string;
  nickname: string;
  bio: string;
  profile_picture_url: string;
  password: string;
  new_password: string;
  confirm_password: string;
}

export function EditProfile() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [currentProfile, setCurrentProfile] = useState<User | null>(null);
  const { register, handleSubmit, reset, formState: { errors } } = useForm<EditProfileForm>();

  useEffect(() => {
    const loadProfile = async () => {
      try {
        const profile = await fetchCurrentUserProfile();
        setCurrentProfile(profile);
        reset({
          username: '',
          nickname: '',
          bio: profile.bio || '',
          profile_picture_url: profile.profile_picture_url || '',
          password: '',
          new_password: '',
          confirm_password: '',
        });
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Failed to load profile');
      } finally {
        setLoading(false);
      }
    };

    loadProfile();
  }, [reset]);

  const onSubmit = async (data: EditProfileForm) => {
    try {
      setError(null);
      
      // 如果用户输入了新密码，则必须验证当前密码
      if (data.new_password && !data.password) {
        setError('Please enter your current password to change it');
        return;
      }

      // 如果用户输入了当前密码，则必须输入新密码
      if (data.password && !data.new_password) {
        setError('Please enter a new password');
        return;
      }

      // 如果用户输入了当前密码和新密码，则必须输入确认密码
      if (data.password && data.new_password && !data.confirm_password) {
        setError('Please confirm your new password');
        return;
      }

      // 如果用户输入了确认密码，则必须与新密码匹配
      if (data.confirm_password && data.confirm_password !== data.new_password) {
        setError('New passwords do not match');
        return;
      }

      // 准备要更新的数据
      const updateData: any = {};

      // 检查每个字段是否有实际变化
      if (data.username && data.username !== currentProfile?.username) {
        updateData.username = data.username;
      }
      if (data.nickname && data.nickname !== currentProfile?.nickname) {
        updateData.nickname = data.nickname;
      }
      if (data.bio && data.bio !== currentProfile?.bio) {
        updateData.bio = data.bio;
      }
      if (data.profile_picture_url && data.profile_picture_url !== currentProfile?.profile_picture_url) {
        updateData.profile_picture_url = data.profile_picture_url;
      }

      // 只有在用户输入了密码相关字段时才添加密码字段
      if (data.password && data.new_password) {
        updateData.password = {
          current_password: data.password,
          new_password: data.new_password
        };
      }

      // 如果没有要更新的数据，直接返回
      if (Object.keys(updateData).length === 0) {
        setError('No changes to update');
        return;
      }

      await updateProfile(updateData);

      // 如果密码更新成功，需要重新登录
      if (data.password && data.new_password) {
        // 清除当前登录状态
        localStorage.removeItem('token');
        // 重定向到登录页面
        navigate('/login', { replace: true });
        return;
      }

      // 更新成功后刷新页面以显示最新数据
      window.location.href = '/profile/me';
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to update profile');
    }
  };

  if (loading) {
    return <div className="text-center py-8">Loading...</div>;
  }

  return (
    <main className="container mx-auto px-4 py-8 max-w-2xl">
      <div className="bg-white rounded-lg shadow p-6">
        <h1 className="text-2xl font-bold mb-6">Edit Profile</h1>
        
        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div>
            <label className="block text-sm font-medium mb-1">Username</label>
            <input
              {...register('username')}
              className="w-full p-2 border rounded text-gray-900 placeholder-gray-400"
              placeholder={currentProfile?.username || 'Enter your username'}
            />
            {errors.username && (
              <p className="text-red-500 text-sm mt-1">{errors.username.message}</p>
            )}
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Nickname</label>
            <input
              {...register('nickname')}
              className="w-full p-2 border rounded text-gray-900 placeholder-gray-400"
              placeholder={currentProfile?.nickname || 'Enter your nickname'}
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Bio</label>
            <textarea
              {...register('bio')}
              className="w-full p-2 border rounded"
              rows={3}
              placeholder="Tell us about yourself"
            />
          </div>

          <div>
            <label className="block text-sm font-medium mb-1">Profile Picture URL</label>
            <input
              {...register('profile_picture_url')}
              className="w-full p-2 border rounded"
              placeholder="https://example.com/image.jpg"
            />
          </div>

          <div className="border-t pt-4 mt-4">
            <h2 className="text-lg font-semibold mb-4">Change Password</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Current Password</label>
                <input
                  type="password"
                  {...register('password')}
                  className="w-full p-2 border rounded"
                  placeholder="Enter your current password"
                />
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">New Password</label>
                <input
                  type="password"
                  {...register('new_password', {
                    minLength: {
                      value: 6,
                      message: 'Password must be at least 6 characters'
                    }
                  })}
                  className="w-full p-2 border rounded"
                  placeholder="Enter new password"
                />
                {errors.new_password && (
                  <p className="text-red-500 text-sm mt-1">{errors.new_password.message}</p>
                )}
              </div>

              <div>
                <label className="block text-sm font-medium mb-1">Confirm New Password</label>
                <input
                  type="password"
                  {...register('confirm_password', {
                    validate: (value, formValues) => 
                      value === formValues.new_password || 'Passwords do not match'
                  })}
                  className="w-full p-2 border rounded"
                  placeholder="Confirm new password"
                />
                {errors.confirm_password && (
                  <p className="text-red-500 text-sm mt-1">{errors.confirm_password.message}</p>
                )}
              </div>
            </div>
          </div>

          {error && (
            <p className="text-red-500 text-sm">{error}</p>
          )}

          <div className="flex gap-4">
            <button
              type="submit"
              className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
            >
              Save Changes
            </button>
            <button
              type="button"
              onClick={() => navigate('/profile/me')}
              className="bg-gray-200 text-gray-800 px-4 py-2 rounded hover:bg-gray-300"
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </main>
  );
} 