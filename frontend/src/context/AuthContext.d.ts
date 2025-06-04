import { type ReactNode } from 'react';
interface AuthContextType {
    loggedIn: boolean;
    token: string | null;
    login: (token: string) => void;
    logout: () => void;
}
export declare function AuthProvider({ children }: {
    children: ReactNode;
}): import("react/jsx-runtime").JSX.Element;
export declare function useAuth(): AuthContextType;
export {};
