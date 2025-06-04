export interface User {
    id: string;
    username: string;
    nickname?: string;
    bio?: string;
    avatar?: string;
    profile_picture_url?: string;
    password?: string;
}
export interface SignupInfo {
    username: string;
    password: string;
    nickname?: string;
}
export interface Credentials {
    username: string;
    password: string;
}
/** 注册 */
export declare function signup(info: SignupInfo): Promise<void>;
/** 登录 */
export declare function login(creds: Credentials): Promise<{
    token: string;
}>;
/** 登出 */
export declare function logout(): Promise<void>;
/** 获取当前用户 ID（从 token） */
export declare function getCurrentUserId(): string | null;
/** 获取任意用户信息（用于访问别人） */
export declare function fetchUser(id: string): Promise<User>;
/** 获取当前用户自己的 profile */
export declare function fetchCurrentUserProfile(): Promise<User>;
/** 更新自己的 profile 信息 */
export declare function updateProfile(fields: {
    username?: string;
    bio?: string;
    profile_picture_url?: string;
}): Promise<void>;
