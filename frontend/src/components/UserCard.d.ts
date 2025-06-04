import type { User } from '../services/userAPI';
interface Props {
    user: User;
    action?: React.ReactNode;
}
export declare function UserCard({ user, action }: Props): import("react/jsx-runtime").JSX.Element;
export {};
