import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { fetchCurrentUserProfile, fetchUser } from '../services/userAPI';
import { fetchTweetFeed } from '../services/tweetAPI';
import { TweetCard } from '../components/TweetCard';
import type { User } from '../services/userAPI';
import type { Tweet } from '../services/tweetAPI';
import { follow, unfollow, block, unblock, isFollowing, isBlocked} from '../services/relationAPI';

export function Profile() {
  const { id } = useParams();          // "me" 或具体用户 id
  const isSelf = !id || id === 'me';

  const navigate = useNavigate();
  const { loggedIn } = useAuth();

  const [user, setUser]   = useState<User | null>(null);
  const [tweets, setTweets] = useState<Tweet[]>([]);
  const [loading, setLoading] = useState(true);
  const [error,   setError]   = useState<string>('');
  const [following,setFollowing] = useState(false);
  const [blocked,setBlocked]     = useState(false);
  

  useEffect(()=>{                     // 进入 profile 时查询关系
    if (isSelf ||!id) return;
    isFollowing(id).then(setFollowing);
    isBlocked(id).then(setBlocked);
  },[id]);

  const toggleFollow = async () =>{
    if (!id) return;
    if(following){
      await unfollow(id);
      setFollowing(false);
    }else{
      await follow(id);
      setFollowing(true);
    }
  };

  const toggleBlock = async () =>{
    if (!id) return;
    if(blocked){
      await unblock(id);
      setBlocked(false);
    }else{
      await block(id);
      setBlocked(true);
      setFollowing(false);          // UX：拉黑后自动取关
    }
  };

  /* --------------- 加载数据 ----------------- */
  useEffect(() => {
    if (!loggedIn) return;

    const load = async () => {
      try {
        setLoading(true);
        setError('');

        // ① 拿用户信息
        const profile = isSelf ? await fetchCurrentUserProfile() : await fetchUser(id!);
        setUser(profile);

        // ② 拿推文
        const all = await fetchTweetFeed();
        // 只过滤出当前用户的推文
        const userTweets = all.filter(t => t.user_id === profile.id);
        setTweets(userTweets);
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

  {isSelf ? (
    <button
      className="mt-2 bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
      onClick={() => alert('Edit profile feature coming soon!')}
    >
      Edit Profile
    </button>
  ) : (
    <div className="mt-3 flex gap-3">
      <button
        onClick={toggleFollow}
        className="px-4 py-2 rounded text-white"
        style={{ background: following ? '#dc2626' : '#0ea5e9' }}
      >
        {following ? 'Unfollow' : 'Follow'}
      </button>
      <button
        onClick={toggleBlock}
        className="px-4 py-2 rounded text-white"
        style={{ background: blocked ? '#7c3aed' : '#64748b' }}
      >
        {blocked ? 'Unblock' : 'Block'}
      </button>
    </div>
  )}
</div>


      <div className="space-y-4">
        {tweets.length === 0
          ? <p className="text-center text-gray-500 py-4">No tweets yet</p>
          : tweets.map(t => (
              <TweetCard
                key={t.id}
                tweet={t}
                onAuthorClick={isSelf ? undefined : () => navigate(`/profile/${t.user_id}`)}
              />
            ))}
      </div>
    </main>
  );
}
