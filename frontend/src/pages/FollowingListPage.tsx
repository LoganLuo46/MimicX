import { useState, useEffect } from 'react';
import { UserCard } from '../components/UserCard';
import { unfollow, getFollowingList } from '../services/relationAPI';
import { type User, fetchUser } from '../services/userAPI';

export default function FollowingListPage() {
  const [following, setFollowing] = useState<User[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadFollowing = async () => {
      try {
        const followingIds = await getFollowingList();
        const users = await Promise.all(
          followingIds.map(id => fetchUser(id))
        );
        setFollowing(users);
      } catch (error) {
        console.error('Failed to load following:', error);
      } finally {
        setLoading(false);
      }
    };
    loadFollowing();
  }, []);

  const handleUnfollow = async (id: string) => {
    try {
      await unfollow(id);
      setFollowing(following.filter(user => user.id !== id));
    } catch (error) {
      console.error('Failed to unfollow:', error);
    }
  };

  if (loading) return <div>Loading...</div>;

  return (
    <main className="max-w-lg mx-auto py-8">
      <h1 className="text-xl font-bold mb-4">Following</h1>
      {following.map(user => (
        <UserCard
          key={user.id}
          user={user}
          action={
            <button
              onClick={() => handleUnfollow(user.id)}
              className="px-3 py-1 rounded text-white bg-sky-600 hover:bg-sky-700"
            >
              Unfollow
            </button>
          }
        />
      ))}
      {following.length === 0 && <p>You are not following anyone.</p>}
    </main>
  );
}
