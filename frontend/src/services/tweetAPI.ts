/* ------------------------------------------------------------------ */
/* ✨  Tweet mock API                                                 */
/* ------------------------------------------------------------------ */

export interface User {
  id: string;
  username: string;
  nickname: string;
}

export interface Tweet {
  id: string;
  content: string;
  author: User;
  createdAt: string;
}

/* ---------- current user helper ---------- */
function getCurrentUser(): User {
  const cached = localStorage.getItem('currentUser');
  if (cached) {
    try {
      return JSON.parse(cached) as User;
    } catch {}
  }
  const listRaw = localStorage.getItem('mockUsers');
  if (!listRaw) throw new Error('No users found in storage');
  const list: User[] = JSON.parse(listRaw);
  if (list.length === 0) throw new Error('No users found in storage');
  return list[0];
}

/* ---------- seed tweets & replies ---------- */
const seedTweets: Tweet[] = [
  {
    id: '1',
    content: 'Hello, Twitter!',
    author: { id: '1', username: 'admin', nickname: 'Admin' },
    createdAt: new Date(Date.now() - 36e5).toISOString(), // 1h ago
  },
  {
    id: '2',
    content: 'This is a mock tweet',
    author: { id: '1', username: 'admin', nickname: 'Admin' },
    createdAt: new Date(Date.now() - 72e5).toISOString(), // 2h ago
  },
];

// RepliesMap 用对象
type RepliesMap = Record<string, Tweet[]>;

const seedReplies: RepliesMap = {
  '1': [
    {
      id: 'r1',
      content: 'Great tweet!',
      author: { id: '2', username: 'user1', nickname: 'User1' },
      createdAt: new Date(Date.now() - 18e5).toISOString(),
    },
  ],
  '2': [
    {
      id: 'r2',
      content: 'Thanks for sharing!',
      author: { id: '3', username: 'user2', nickname: 'User2' },
      createdAt: new Date(Date.now() - 9e5).toISOString(),
    },
  ],
};

/* ---------- localStorage helpers ---------- */
const TWEETS_KEY = 'mockTweets';
const REPLIES_KEY = 'mockReplies';

function saveTweetsToStorage(list: Tweet[]) {
  localStorage.setItem(TWEETS_KEY, JSON.stringify(list));
}
function loadTweetsFromStorage(): Tweet[] {
  const raw = localStorage.getItem(TWEETS_KEY);
  return raw ? (JSON.parse(raw) as Tweet[]) : seedTweets;
}
function saveRepliesToStorage(map: RepliesMap) {
  localStorage.setItem(REPLIES_KEY, JSON.stringify(map));
}
function loadRepliesFromStorage(): RepliesMap {
  const raw = localStorage.getItem(REPLIES_KEY);
  return raw ? (JSON.parse(raw) as RepliesMap) : seedReplies;
}

/* ---------- 初始化：写入种子数据（仅一次） ---------- */
if (!localStorage.getItem(TWEETS_KEY)) saveTweetsToStorage(seedTweets);
if (!localStorage.getItem(REPLIES_KEY)) saveRepliesToStorage(seedReplies);

/* ---------- public API ---------- */

/** 获取全部推文（倒序） */
export async function fetchTweets(): Promise<Tweet[]> {
  const list = loadTweetsFromStorage();
  return new Promise(res => setTimeout(() => res(list), 400));
}

/** 按作者过滤推文 —— Profile 页面使用 */
export async function fetchTweetsByAuthor(authorId: string): Promise<Tweet[]> {
  const list = loadTweetsFromStorage();
  return new Promise(res =>
    setTimeout(() => res(list.filter(t => t.author.id === authorId)), 300)
  );
}

/** 新建推文 */
export async function createTweet(content: string): Promise<Tweet> {
  const user = getCurrentUser();
  const newTweet: Tweet = {
    id: Date.now().toString(),
    content,
    author: user,
    createdAt: new Date().toISOString(),
  };
  const list = [newTweet, ...loadTweetsFromStorage()];
  saveTweetsToStorage(list);
  return Promise.resolve(newTweet);
}

/** 获取某 tweet 回复 */
export async function fetchReplies(tweetId: string): Promise<Tweet[]> {
  const map = loadRepliesFromStorage();
  return new Promise(res =>
    setTimeout(() => res(map[String(tweetId)] ?? []), 400)
  );
}

/** 创建回复 */
export async function createReply(
  tweetId: string,
  content: string
): Promise<Tweet> {
  const user = getCurrentUser();
  const reply: Tweet = {
    id: `r${Date.now()}`,
    content,
    author: user,
    createdAt: new Date().toISOString(),
  };
  const map = loadRepliesFromStorage();
  if (!map[tweetId]) map[tweetId] = [];
  map[tweetId].push(reply);
  saveRepliesToStorage(map);
  return Promise.resolve(reply);
}

/** 别名：兼容旧代码 */
export const postTweet = createTweet;
