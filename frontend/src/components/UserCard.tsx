import type { User } from '../services/userAPI';

interface Props {
  user: User;
  action?: React.ReactNode;          // 右侧按钮区
}

export function UserCard({ user, action }: Props) {
  return (
    <div className="flex items-center justify-between py-2 border-b">
      <div className="flex items-center gap-3">
        {/* 头像占位，可换成 <img src={user.avatar} …/> */}
        <div className="size-10 rounded-full bg-gray-300" />
        <div>
          <p className="font-medium">{user.nickname || user.username}</p>
          <p className="text-gray-500 text-sm">@{user.username}</p>
        </div>
      </div>
      {action}
    </div>
  );
}
