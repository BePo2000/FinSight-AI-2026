'use client';

import React, { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { motion } from 'motion/react';
import { TrendingUp, User, Mail, Phone, LogOut, Shield, Bell, BookMarked } from 'lucide-react';

interface UserData {
  id: number;
  full_name: string;
  email: string;
  phone?: string;
  role: string;
}

export default function ProfilePage() {
  const router = useRouter();
  const [user, setUser] = useState<UserData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const stored = localStorage.getItem('finsight_user');
    const token = localStorage.getItem('finsight_token');
    if (!stored || !token) {
      router.push('/login');
      return;
    }
    try {
      setUser(JSON.parse(stored));
    } catch {
      router.push('/login');
    }
    setLoading(false);
  }, [router]);

  const handleLogout = () => {
    localStorage.removeItem('finsight_token');
    localStorage.removeItem('finsight_user');
    router.push('/login');
  };

  if (loading || !user) {
    return (
      <div className="min-h-screen bg-[#0B132B] flex items-center justify-center">
        <div className="w-10 h-10 border-4 border-[#D4AF37] border-t-transparent rounded-full animate-spin" />
      </div>
    );
  }

  const initials = user.full_name
    .split(' ')
    .map(n => n[0])
    .join('')
    .slice(0, 2)
    .toUpperCase();

  const stats = [
    { icon: Bell, label: 'التنبيهات النشطة', value: '0', color: 'text-amber-400' },
    { icon: BookMarked, label: 'قائمة المتابعة', value: '0', color: 'text-emerald-400' },
    { icon: Shield, label: 'مستوى الحساب', value: user.role === 'admin' ? 'مدير' : 'مستخدم', color: 'text-blue-400' },
  ];

  return (
    <div className="min-h-screen bg-[#0B132B] p-6" dir="rtl">
      {/* Background glow */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-0 right-1/4 w-96 h-96 bg-[#D4AF37]/8 rounded-full blur-3xl" />
      </div>

      <div className="relative max-w-2xl mx-auto">
        {/* Header nav */}
        <div className="flex items-center justify-between mb-8">
          <Link href="/" className="flex items-center gap-2 text-[#D4AF37] font-bold">
            <TrendingUp className="w-5 h-5" />
            FinSight-AI
          </Link>
          <button
            id="logout-btn"
            onClick={handleLogout}
            className="flex items-center gap-2 text-slate-400 hover:text-rose-400 transition-colors text-sm font-medium"
          >
            <LogOut className="w-4 h-4" />
            تسجيل الخروج
          </button>
        </div>

        {/* Profile card */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="bg-[#1C2541] border border-[#3A506B] rounded-3xl overflow-hidden shadow-2xl mb-6"
        >
          <div className="h-1.5 bg-gradient-to-r from-[#0B132B] via-[#D4AF37] to-[#0B132B]" />
          
          <div className="p-8">
            {/* Avatar + name */}
            <div className="flex items-center gap-5 mb-8">
              <div className="w-20 h-20 rounded-2xl bg-[#D4AF37] flex items-center justify-center text-white text-2xl font-bold shadow-lg shadow-[#D4AF37]/30 flex-shrink-0">
                {initials}
              </div>
              <div>
                <h1 className="text-2xl font-bold text-white">{user.full_name}</h1>
                <p className="text-slate-400 text-sm mt-0.5">{user.email}</p>
                <span className={`inline-block mt-2 text-xs font-bold px-3 py-1 rounded-full ${
                  user.role === 'admin'
                    ? 'bg-purple-500/20 text-purple-400 border border-purple-500/30'
                    : 'bg-[#D4AF37]/20 text-[#D4AF37] border border-[#D4AF37]/30'
                }`}>
                  {user.role === 'admin' ? '⚡ مدير النظام' : '✦ مستخدم'}
                </span>
              </div>
            </div>

            {/* Info fields */}
            <div className="space-y-4">
              {[
                { icon: User, label: 'الاسم الكامل', value: user.full_name },
                { icon: Mail, label: 'البريد الإلكتروني', value: user.email },
                { icon: Phone, label: 'رقم الهاتف', value: user.phone || '—' },
              ].map(({ icon: Icon, label, value }) => (
                <div key={label} className="flex items-center gap-4 p-4 bg-[#0B132B] rounded-xl border border-[#3A506B]">
                  <div className="w-9 h-9 rounded-xl bg-[#D4AF37]/10 flex items-center justify-center flex-shrink-0">
                    <Icon className="w-4 h-4 text-[#D4AF37]" />
                  </div>
                  <div>
                    <p className="text-slate-500 text-xs font-medium">{label}</p>
                    <p className="text-white text-sm font-semibold mt-0.5">{value}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>
        </motion.div>

        {/* Stats cards */}
        <div className="grid grid-cols-3 gap-4 mb-6">
          {stats.map(({ icon: Icon, label, value, color }) => (
            <motion.div
              key={label}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              className="bg-[#1C2541] border border-[#3A506B] rounded-2xl p-5 text-center"
            >
              <Icon className={`w-6 h-6 mx-auto mb-2 ${color}`} />
              <p className="text-white text-xl font-bold">{value}</p>
              <p className="text-slate-500 text-xs mt-1">{label}</p>
            </motion.div>
          ))}
        </div>

        {/* Actions */}
        <div className="flex gap-3">
          <Link href="/" className="flex-1 py-3.5 bg-[#D4AF37] hover:bg-[#C5A017] text-white font-bold rounded-xl text-center transition-all text-sm">
            العودة للداشبورد
          </Link>
          <button
            onClick={handleLogout}
            className="flex-1 py-3.5 bg-[#1C2541] hover:bg-rose-500/10 border border-[#3A506B] hover:border-rose-500/30 text-slate-400 hover:text-rose-400 font-bold rounded-xl transition-all text-sm"
          >
            تسجيل الخروج
          </button>
        </div>
      </div>
    </div>
  );
}
