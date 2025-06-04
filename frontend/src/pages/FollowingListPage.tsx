import { useEffect, useState } from 'react';
import { fetchFollowing, unfollow } from '../services/relationAPI';
import { fetchUser, type User } from '../services/userAPI';
import { UserCard } from '../components/UserCard';

export default function FollowingListPage() {
  const [list, setList] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      const ids = await fetchFollowing();
      const users = await Promise.all(ids.map(id => fetchUser(String(id))));
      setList(users);
      setLoading(false);
    })();
  }, []);

  const handleUnfollow = async (id: number) => {
    await unfollow(id);
    setList(list.filter(u => +u.id !== id));
  };

  if (loading) return <div className="text-center py-8">Loading…</div>;

  return (
    <main className="max-w-lg mx-auto py-8">
      <h1 className="text-xl font-bold mb-4">Following</h1>
      {list.length === 0 && <p>You are not following anyone.</p>}
      {list.map(u => (
        <UserCard
          key={u.id}
          user={u}
          action={
            <button
              onClick={() => handleUnfollow(+u.id)}
              className="px-3 py-1 rounded text-white bg-red-600 hover:bg-red-700"
            >
              Unfollow
            </button>
          }
        />
      ))}
    </main>
  );
}
