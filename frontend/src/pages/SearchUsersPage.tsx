import { useState } from 'react';
import { UserCard } from '../components/UserCard';
import { follow, unfollow, isFollowing } from '../services/relationAPI';
import { type User, searchUsers } from '../services/userAPI';

export default function SearchUsersPage() {
  const [keyword, setKeyword] = useState('');
  const [results, setResults] = useState<User[]>([]);
  const [loading, setLoading] = useState(false);
  const [followingStatus, setFollowingStatus] = useState<Record<string, boolean>>({});

  const handleSearch = async () => {
    if (!keyword.trim()) return;
    setLoading(true);
    try {
      const users = await searchUsers(keyword);
      setResults(users);
      // Check following status for each user
      const statuses: Record<string, boolean> = {};
      await Promise.all(
        users.map(async user => {
          statuses[user.id] = await isFollowing(user.id);
        })
      );
      setFollowingStatus(statuses);
    } catch (error) {
      console.error('Search failed:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleFollow = async (user: User) => {
    try {
      if (followingStatus[user.id]) {
        await unfollow(user.id);
        setFollowingStatus(prev => ({ ...prev, [user.id]: false }));
      } else {
        await follow(user.id);
        setFollowingStatus(prev => ({ ...prev, [user.id]: true }));
      }
    } catch (error) {
      console.error('Failed to follow/unfollow:', error);
    }
  };

  return (
    <main className="max-w-lg mx-auto py-8">
      <h1 className="text-xl font-bold mb-4">Search Users</h1>
      <div className="flex gap-2 mb-4">
        <input
          value={keyword}
          onChange={e => setKeyword(e.target.value)}
          onKeyDown={e => e.key === 'Enter' && handleSearch()}
          className="flex-1 border rounded px-3 py-2"
          placeholder="Enter username or nickname"
        />
        <button
          onClick={handleSearch}
          className="px-4 py-2 rounded text-white bg-sky-600 hover:bg-sky-700"
        >
          Search
        </button>
      </div>

      {loading && <p>Loading…</p>}
      {results.map(user => (
        <UserCard
          key={user.id}
          user={user}
          action={
            <button
              onClick={() => handleFollow(user)}
              className={`px-3 py-1 rounded text-white ${
                followingStatus[user.id]
                  ? 'bg-gray-600 hover:bg-gray-700'
                  : 'bg-sky-600 hover:bg-sky-700'
              }`}
            >
              {followingStatus[user.id] ? 'Unfollow' : 'Follow'}
            </button>
          }
        />
      ))}
      {!loading && results.length === 0 && keyword && <p>No results found.</p>}
    </main>
  );
}
