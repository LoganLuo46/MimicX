interface ErrorFallbackProps {
    error: Error;
    onRetry?: () => void;
    className?: string;
}
export declare function ErrorFallback({ error, onRetry, className }: ErrorFallbackProps): import("react/jsx-runtime").JSX.Element;
export {};
