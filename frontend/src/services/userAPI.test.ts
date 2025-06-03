import * as userAPI from './userAPI';

describe('userAPI service', () => {
  beforeEach(() => {
    localStorage.clear();
    localStorage.setItem('mockUsers', JSON.stringify([
      { id: '1', username: 'admin', nickname: 'Admin', password: 'admin' },
      { id: '2', username: 'user1', nickname: 'User1', password: '123456' }
    ]));
    localStorage.setItem('currentUser', JSON.stringify({ id: '1', username: 'admin', nickname: 'Admin' }));
  });

  it('should be defined', () => {
    expect(userAPI).toBeDefined();
  });

  it('signup should add a new user and set as current', async () => {
    await userAPI.signup({ username: 'newuser', nickname: 'New', password: 'pw' });
    const users: any[] = JSON.parse(localStorage.getItem('mockUsers')!);
    expect(users.some((u: any) => u.username === 'newuser')).toBe(true);
    const current = JSON.parse(localStorage.getItem('currentUser')!);
    expect(current.username).toBe('newuser');
  });

  it('signup should throw if username exists', async () => {
    await expect(userAPI.signup({ username: 'admin', nickname: 'Admin', password: 'admin' })).rejects.toThrow('Username already exists');
  });

  it('login should succeed with correct credentials', async () => {
    const res = await userAPI.login({ username: 'admin', password: 'admin' });
    expect(res.user.username).toBe('admin');
    expect(res.token).toBe('mock');
    const current = JSON.parse(localStorage.getItem('currentUser')!);
    expect(current.username).toBe('admin');
  });

  it('login should throw with wrong credentials', async () => {
    await expect(userAPI.login({ username: 'admin', password: 'wrong' })).rejects.toThrow('Invalid username or password');
  });

  it('fetchCurrentUser returns current user', async () => {
    const user = await userAPI.fetchCurrentUser();
    expect(user.username).toBe('admin');
  });

  it('fetchCurrentUser throws if no user', async () => {
    localStorage.removeItem('currentUser');
    await expect(userAPI.fetchCurrentUser()).rejects.toThrow();
  });

  it('fetchUser returns current user if id matches', async () => {
    const user = await userAPI.fetchUser('1');
    expect(user.username).toBe('admin');
  });

  it('fetchUser returns user by id', async () => {
    localStorage.setItem('currentUser', JSON.stringify({ id: '2', username: 'user1', nickname: 'User1' }));
    const user = await userAPI.fetchUser('1');
    expect(user.username).toBe('admin');
  });

  it('fetchUser throws if user not found', async () => {
    await expect(userAPI.fetchUser('999')).rejects.toThrow('User not found');
  });
}); 