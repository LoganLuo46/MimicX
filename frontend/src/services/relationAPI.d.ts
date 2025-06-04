export declare function follow(userId: string | number): Promise<Axios.AxiosXHR<unknown>>;
export declare function unfollow(userId: string | number): Promise<Axios.AxiosXHR<unknown>>;
export declare function block(userId: string | number): Promise<Axios.AxiosXHR<unknown>>;
export declare function unblock(userId: string | number): Promise<Axios.AxiosXHR<unknown>>;
export declare function fetchFollowing(): Promise<number[]>;
export declare function fetchBlocked(): Promise<number[]>;
export declare function isFollowing(targetId: string | number): Promise<boolean>;
export declare function isBlocked(targetId: string | number): Promise<boolean>;
