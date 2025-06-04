import { useEffect, useState } from 'react';
import { fetchBlocked, unblock } from '../services/relationAPI';
import { fetchUser, type User } from '../services/userAPI';
import { UserCard } from '../components/UserCard';

export default function BlockedListPage() {
  const [list, setList] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      const ids = await fetchBlocked();
      const users = await Promise.all(ids.map(id => fetchUser(String(id))));
      setList(users);
      setLoading(false);
    })();
  }, []);

  const handleUnblock = async (id: number) => {
    await unblock(id);
    setList(list.filter(u => +u.id !== id));
  };

  if (loading) return <div className="text-center py-8">Loading…</div>;

  return (
    <main className="max-w-lg mx-auto py-8">
      <h1 className="text-xl font-bold mb-4">Blocked Users</h1>
      {list.length === 0 && <p>You have not blocked anyone.</p>}
      {list.map(u => (
        <UserCard
          key={u.id}
          user={u}
          action={
            <button
              onClick={() => handleUnblock(+u.id)}
              className="px-3 py-1 rounded text-white bg-purple-600 hover:bg-purple-700"
            >
              Unblock
            </button>
          }
        />
      ))}
    </main>
  );
}
