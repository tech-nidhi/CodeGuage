'use client';

import React, { createContext, useContext, useState, useEffect } from 'react';

export interface User {
  name: string;
  email: string;
  avatarUrl?: string;
}

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  signup: (name: string, email: string, password: string) => Promise<void>;
  logout: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Check local storage for session tokens & profile info on mount
    const cachedUser = localStorage.getItem('codegauge_user');
    const token = localStorage.getItem('codegauge_token');
    
    if (cachedUser && token) {
      try {
        setUser(JSON.parse(cachedUser));
      } catch (e) {
        localStorage.removeItem('codegauge_user');
        localStorage.removeItem('codegauge_token');
      }
    }
    setIsLoading(false);
  }, []);

  const login = async (email: string, password: string): Promise<void> => {
    setIsLoading(true);
    // Simulate a brief API network delay (500ms)
    await new Promise((resolve) => setTimeout(resolve, 600));

    // Mock verification (accepts any credentials, but extracts username from email prefix for clean display)
    const namePrefix = email.split('@')[0];
    const formattedName = namePrefix
      .split('.')
      .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
      .join(' ');
      
    const authenticatedUser: User = {
      name: formattedName || 'Developer',
      email: email,
    };

    setUser(authenticatedUser);
    localStorage.setItem('codegauge_user', JSON.stringify(authenticatedUser));
    localStorage.setItem('codegauge_token', 'mock-jwt-token-value-here');
    setIsLoading(false);
  };

  const signup = async (name: string, email: string, password: string): Promise<void> => {
    setIsLoading(true);
    // Simulate a brief API network delay (500ms)
    await new Promise((resolve) => setTimeout(resolve, 600));

    const authenticatedUser: User = {
      name: name,
      email: email,
    };

    setUser(authenticatedUser);
    localStorage.setItem('codegauge_user', JSON.stringify(authenticatedUser));
    localStorage.setItem('codegauge_token', 'mock-jwt-token-value-here');
    setIsLoading(false);
  };

  const logout = () => {
    setUser(null);
    localStorage.removeItem('codegauge_user');
    localStorage.removeItem('codegauge_token');
  };

  const isAuthenticated = user !== null;

  return (
    <AuthContext.Provider value={{ user, isAuthenticated, isLoading, login, signup, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}
