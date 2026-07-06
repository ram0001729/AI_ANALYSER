import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';

const Login = () => {
  const navigate = useNavigate();
  const [isLogin, setIsLogin] = useState(true);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    try {
      if (isLogin) {
        const formData = new URLSearchParams();
        formData.append('username', email);
        formData.append('password', password);
        
        const response = await fetch('http://localhost:8000/api/v1/login', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
          },
          body: formData,
        });
        
        if (!response.ok) {
          throw new Error('Invalid credentials');
        }
        
        const data = await response.json();
        localStorage.setItem('token', data.access_token);
        navigate('/dashboard');
      } else {
        const response = await fetch('http://localhost:8000/api/v1/signup', {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({ email, password, full_name: fullName }),
        });
        
        if (!response.ok) {
          const data = await response.json();
          throw new Error(data.detail || 'Signup failed');
        }
        
        // Auto-login after signup
        setIsLogin(true);
        setError('Signup successful! Please log in.');
      }
    } catch (err: any) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-black flex items-center justify-center p-4">
      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: "easeOut" }}
        className="glass-card p-8 rounded-2xl w-full max-w-md relative overflow-hidden"
      >
        <div className="absolute top-0 left-0 w-full h-1 bg-[#ffff00]" />
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-[#ffff00] mb-2">
            Friendly Hypatia
          </h1>
          <p className="text-[#ffff00]">
            {isLogin ? 'Sign in to your account' : 'Create a new account'}
          </p>
        </div>

        {error && (
          <div className="mb-4 p-3 rounded-lg bg-black border border-[#ffff00] text-[#ffff00] text-sm">
            {error}
          </div>
        )}

        <form className="space-y-4" onSubmit={handleSubmit}>
          {!isLogin && (
            <div>
              <label className="block text-sm font-medium text-[#ffff00] mb-1">Full Name</label>
              <input 
                type="text" 
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full bg-black border border-[#ffff00] rounded-lg px-4 py-2 text-[#ffff00] focus:outline-none focus:ring-2 focus:ring-[#ffff00] transition-shadow placeholder-[#ffff00]/50"
                placeholder="Ada Lovelace"
                required
              />
            </div>
          )}
          <div>
            <label className="block text-sm font-medium text-[#ffff00] mb-1">Email</label>
            <input 
              type="email" 
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full bg-black border border-[#ffff00] rounded-lg px-4 py-2 text-[#ffff00] focus:outline-none focus:ring-2 focus:ring-[#ffff00] transition-shadow placeholder-[#ffff00]/50"
              placeholder="developer@example.com"
              required
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-[#ffff00] mb-1">Password</label>
            <input 
              type="password" 
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full bg-black border border-[#ffff00] rounded-lg px-4 py-2 text-[#ffff00] focus:outline-none focus:ring-2 focus:ring-[#ffff00] transition-shadow placeholder-[#ffff00]/50"
              placeholder="••••••••"
              required
            />
          </div>
          
          <button 
            type="submit"
            disabled={loading}
            className="w-full bg-[#ffff00] hover:bg-black hover:text-[#ffff00] border border-[#ffff00] text-black font-semibold py-2 rounded-lg transition-colors mt-6 cursor-pointer shadow-[0_0_15px_rgba(255,255,0,0.3)] hover:shadow-[0_0_25px_rgba(255,255,0,0.5)] disabled:opacity-50"
          >
            {loading ? 'Processing...' : (isLogin ? 'Sign In' : 'Sign Up')}
          </button>
        </form>

        <div className="mt-6 text-center text-sm">
          <button 
            type="button" 
            onClick={() => setIsLogin(!isLogin)}
            className="text-[#ffff00] hover:underline transition-colors"
          >
            {isLogin ? "Don't have an account? Sign up" : "Already have an account? Sign in"}
          </button>
        </div>
      </motion.div>
    </div>
  );
};

export default Login;
