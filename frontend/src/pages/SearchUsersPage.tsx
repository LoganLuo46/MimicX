import { useState } from 'react';
import { axiosInstance } from '../services/http';
import { UserCard } from '../components/UserCard';
import { follow, unfollow, isFollowing } from '../services/relationAPI';
import { type User } from '../services/userAPI';

export default function SearchUsersPage() {
  const [keyword, setKeyword] = useState('');
  const [results, setResults] = useState<(User & { following: boolean })[]>([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    if (!keyword.trim()) return;
    setLoading(true);
    const { data } = await axiosInstance.get<User[]>('/users/search', {
      params: { keyword }
    });
    // 标记每条结果当前是否已关注
    const enriched = await Promise.all(
      data.map(async u => ({
        ...u,
        following: await isFollowing(u.id)
      }))
    );
    setResults(enriched);
    setLoading(false);
  };

  const toggleFollow = async (u: User & { following: boolean }) => {
    if (u.following) await unfollow(u.id);
    else await follow(u.id);
    setResults(results.map(r => (r.id === u.id ? { ...r, following: !u.following } : r)));
  };

  return (
    <main className="max-w-lg mx-auto py-8">
      <h1 className="text-xl font-bold mb-4">Search Users</h1>
      <div className="flex gap-2 mb-4">
        <input
          value={keyword}
          onChange={e => setKeyword(e.target.value)}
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
      {results.map(u => (
        <UserCard
          key={u.id}
          user={u}
          action={
            <button
              onClick={() => toggleFollow(u)}
              className="px-3 py-1 rounded text-white"
              style={{ background: u.following ? '#dc2626' : '#0ea5e9' }}
            >
              {u.following ? 'Unfollow' : 'Follow'}
            </button>
          }
        />
      ))}
      {!loading && results.length === 0 && <p>No results.</p>}
    </main>
  );
}
