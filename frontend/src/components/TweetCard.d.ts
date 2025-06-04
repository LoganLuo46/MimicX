import type { Tweet } from '../services/tweetAPI';
interface TweetCardProps {
    tweet: Tweet;
    className?: string;
    onAuthorClick?: () => void;
}
export declare function TweetCard({ tweet, className, onAuthorClick }: TweetCardProps): import("react/jsx-runtime").JSX.Element;
export {};
