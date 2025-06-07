import { useState, useEffect } from 'react';
import { UserCard } from '../components/UserCard';
import { unblock, getBlockedList } from '../services/relationAPI';
import { type User, fetchUser } from '../services/userAPI';

export default function BlockedListPage() {
  const [blocked, setBlocked] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadBlocked = async () => {
      try {
        const blockedIds = await getBlockedList();
        const users = await Promise.all(
          blockedIds.map(id => fetchUser(id))
        );
        setBlocked(users);
      } catch (error) {
        console.error('Failed to load blocked users:', error);
      } finally {
        setLoading(false);
      }
    };
    loadBlocked();
  }, []);

  const handleUnblock = async (id: string) => {
    try {
      await unblock(id);
      setBlocked(blocked.filter(user => user.id !== id));
    } catch (error) {
      console.error('Failed to unblock:', error);
    }
  };

  if (loading) return <div>Loading...</div>;

  return (
    <main className="max-w-lg mx-auto py-8">
      <h1 className="text-xl font-bold mb-4">Blocked Users</h1>
      {blocked.map(user => (
        <UserCard
          key={user.id}
          user={user}
          action={
            <button
              onClick={() => handleUnblock(user.id)}
              className="px-3 py-1 rounded text-white bg-sky-600 hover:bg-sky-700"
            >
              Unblock
            </button>
          }
        />
      ))}
      {blocked.length === 0 && <p>You have not blocked any users.</p>}
    </main>
  );
}
