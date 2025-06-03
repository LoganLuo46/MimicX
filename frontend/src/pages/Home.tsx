import React from 'react';
import { TweetList } from '../components/TweetList';
import { useNavigate, useLocation } from 'react-router-dom';

export function Home() {
  const navigate = useNavigate();
  const location = useLocation();

  return (
    <main className="min-h-screen bg-gray-100 flex flex-col items-center py-10">
      <div className="w-full max-w-2xl flex items-center justify-between mb-8 bg-white rounded-xl shadow p-6">
        <h1 className="text-3xl font-extrabold text-gray-800">Home</h1>
        <button
          className="bg-blue-600 text-white px-6 py-2 rounded-full shadow hover:bg-blue-700 transition"
          onClick={() => navigate('/post')}
        >
          Post
        </button>
      </div>
      <div className="w-full max-w-2xl">
        <TweetList key={location.search} />
      </div>
    </main>
  );
} 