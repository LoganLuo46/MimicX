import { render, screen } from '@testing-library/react';

describe('Smoke test', () => {
  it('renders hello text', () => {
    render(<div>Hello</div>);
    expect(screen.getByText('Hello')).toBeInTheDocument();
  });
}); 