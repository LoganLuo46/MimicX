/* ------------------------------------------------------------------ */
/* ✨  User / Auth mock API                                           */
/* ------------------------------------------------------------------ */

interface Credentials {
  username: string;
  password: string;
}

export interface User {
  id: string;
  username: string;
  nickname: string;
  /** 仅本地 mock 时保存，前端不会用到 */
  password?: string;
}

interface LoginResponse {
  token: string;
  user: User;
}

/* ---------- localStorage helpers ---------- */

function safeJSONParse<T>(raw: string | null): T | null {
  if (!raw) return null;
  try {
    return JSON.parse(raw) as T;
  } catch {
    return null;        // 数据损坏时返回 null
  }
}

function getUsers(): User[] {
  return safeJSONParse<User[]>(localStorage.getItem('mockUsers')) ?? [];
}
function saveUsers(list: User[]) {
  localStorage.setItem('mockUsers', JSON.stringify(list));
}

function getCurrentUser(): User | null {
  return safeJSONParse<User>(localStorage.getItem('currentUser'));
}
function saveCurrentUser(user: User) {
  localStorage.setItem('currentUser', JSON.stringify(user));
}

/* ---------- ⚙️ 1.  写入种子用户 ---------- */

(function ensureSeedUsers() {
  if (localStorage.getItem('mockUsers')) return;        // 已存在则跳过
  const seed: User[] = [
    { id: '1', username: 'admin', nickname: 'Admin', password: 'admin' },
    { id: '2', username: 'user1', nickname: 'User1', password: '123456' }
  ];
  saveUsers(seed);
})();

/* ---------- public API ---------- */

/** 注册 —— 把新用户写入 mockUsers，并立即设为当前登录用户 */
export async function signup(
  info: Omit<User, 'id'> & { password: string }
): Promise<void> {
  const users = getUsers();
  if (users.some(u => u.username === info.username)) {
    throw new Error('Username already exists');
  }

  const newUser: User = {
    id: Date.now().toString(),
    username: info.username,
    nickname: info.nickname,
    password: info.password
  };

  users.push(newUser);
  saveUsers(users);
  saveCurrentUser({ id: newUser.id, username: newUser.username, nickname: newUser.nickname });
}

/** 登录 —— 仅检查用户名/密码是否匹配 */
export async function login(
  credentials: Credentials
): Promise<LoginResponse> {
  const users = getUsers();
  const match = users.find(
    u => u.username === credentials.username && u.password === credentials.password
  );
  if (!match) throw new Error('Invalid username or password');

  const publicUser = { id: match.id, username: match.username, nickname: match.nickname };
  saveCurrentUser(publicUser);           // 保证 profile 页面可读取

  return new Promise(resolve =>
    setTimeout(() => resolve({ token: 'mock', user: publicUser }), 500)
  );
}

/** 当前登录用户（优先从 currentUser 字段读取） */
export async function fetchCurrentUser(): Promise<User> {
  const user = getCurrentUser();
  if (user) return user;
  throw new Error('No user found in local storage – please log in again');
}

/** 按 id 查询任意用户 */
export async function fetchUser(id: string): Promise<User> {
  const cached = getCurrentUser();
  if (cached && cached.id === id) return cached;

  const user = getUsers().find(u => u.id === id);
  if (!user) throw new Error('User not found');
  return { id: user.id, username: user.username, nickname: user.nickname };
}
