import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { fetchCurrentUser, fetchUser } from '../services/userAPI';
import { fetchTweets } from '../services/tweetAPI';
import { TweetCard } from '../components/TweetCard';
import type { User } from '../services/userAPI';
import type { Tweet } from '../services/tweetAPI';

export function Profile() {
  const { id } = useParams();          // “me” 或具体用户 id
  const isSelf = !id || id === 'me';

  const navigate = useNavigate();
  const { loggedIn } = useAuth();

  const [user, setUser]   = useState<User | null>(null);
  const [tweets, setTweets] = useState<Tweet[]>([]);
  const [loading, setLoading] = useState(true);
  const [error,   setError]   = useState<string>('');

  /* --------------- 加载数据 ----------------- */
  useEffect(() => {
    if (!loggedIn) return;

    const load = async () => {
      try {
        setLoading(true);
        setError('');

        // ① 拿用户信息
        const profile = isSelf ? await fetchCurrentUser() : await fetchUser(id!);
        setUser(profile);

        // ② 拿推文
        const all = await fetchTweets();
        setTweets(all.filter(t => t.author.id === profile.id));
      } catch (err) {
        console.error('Profile load error', err);
        setError(err instanceof Error ? err.message : 'Failed to load profile');
      } finally {
        setLoading(false);
      }
    };

    load();
  }, [id, loggedIn, isSelf]);

  /* ----------------- 渲染 ------------------- */
  if (!loggedIn) return null;
  if (loading)   return <div className="text-center py-8">Loading…</div>;
  if (error)     return <div className="text-center text-red-600 py-8">{error}</div>;
  if (!user)     return <div className="text-center py-8">User not found</div>;

  return (
    <main className="container mx-auto px-4 py-8 max-w-2xl">
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h1 className="text-2xl font-bold mb-2">{user.nickname}</h1>
        <p className="text-gray-600">@{user.username}</p>
        {id === 'me' && (
          <button
            className="mt-2 bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
            onClick={() => alert('Edit profile feature coming soon!')}
          >
            Edit Profile
          </button>
        )}
      </div>

      <div className="space-y-4">
        {tweets.length === 0
          ? <p className="text-center text-gray-500 py-4">No tweets yet</p>
          : tweets.map(t => (
              <TweetCard
                key={t.id}
                tweet={t}
                onAuthorClick={isSelf ? undefined : () => navigate(`/profile/${t.author.id}`)}
              />
            ))}
      </div>
    </main>
  );
}
