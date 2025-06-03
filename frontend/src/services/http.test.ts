import * as http from './http';

// Mock Vite's import.meta.env
jest.mock('vite', () => ({
  env: {
    VITE_API_BASE: 'http://localhost:3000'
  }
}));

describe('http', () => {
  it('should be defined', () => {
    expect(http).toBeDefined();
  });
}); 