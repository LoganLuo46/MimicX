import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { fetchCurrentUserProfile, fetchUser } from '../services/userAPI';
import { fetchTweetFeed, fetchUserTweets } from '../services/tweetAPI';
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
  const [currentPage, setCurrentPage] = useState(1);
  const [hasMore, setHasMore] = useState(true);
  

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
        const response = isSelf 
          ? await fetchTweetFeed(currentPage)
          : await fetchUserTweets(id!, currentPage);
        
        console.log('Feed Response:', {
          total: response.total,
          current_page: response.current_page,
          has_more: response.has_more,
          posts_count: response.posts.length
        });
        
        // 更新状态
        setTweets(prevTweets => [...prevTweets, ...response.posts]);
        setHasMore(response.has_more);
        setCurrentPage(response.current_page);
      } catch (err) {
        console.error('Profile load error', err);
        setError(err instanceof Error ? err.message : 'Failed to load profile');
      } finally {
        setLoading(false);
      }
    };

    load();
  }, [id, loggedIn, isSelf, currentPage]);

  // 加载更多推文
  const loadMore = () => {
    if (hasMore && !loading) {
      setCurrentPage(prev => prev + 1);
    }
  };

  /* ----------------- 渲染 ------------------- */
  if (!loggedIn) return null;
  if (loading && tweets.length === 0) return <div className="text-center py-8">Loading…</div>;
  if (error) return <div className="text-center text-red-600 py-8">{error}</div>;
  if (!user) return <div className="text-center py-8">User not found</div>;

  return (
    <main className="container mx-auto px-4 py-8 max-w-2xl">
      <div className="bg-white rounded-lg shadow p-6 mb-6">
        <h1 className="text-2xl font-bold mb-2">{user.nickname}</h1>
        <p className="text-gray-600">@{user.username}</p>

        {isSelf ? (
          <button
            className="mt-2 bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
            onClick={() => navigate('/profile/edit')}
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
        {hasMore && (
          <button
            onClick={loadMore}
            className="w-full py-2 text-blue-600 hover:text-blue-800"
            disabled={loading}
          >
            {loading ? 'Loading...' : 'Load More'}
          </button>
        )}
      </div>
    </main>
  );
}
