'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { motion } from 'motion/react';
import { TrendingUp, Mail, Lock, Eye, EyeOff, Loader2, ArrowRight } from 'lucide-react';

export default function LoginPage() {
  const router = useRouter();
  const [form, setForm] = useState({ email: '', password: '' });
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const res = await fetch('/api/users/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      });
      const data = await res.json();

      if (!res.ok) {
        setError(data.detail || 'بيانات خاطئة، حاول مرة أخرى');
        return;
      }

      localStorage.setItem('finsight_token', data.data.access_token);
      localStorage.setItem('finsight_user', JSON.stringify(data.data.user));
      router.push('/');
    } catch {
      setError('خطأ في الاتصال بالشبكة');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#0B132B] flex items-center justify-center p-4">
      {/* Background glow */}
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-96 h-96 bg-[#D4AF37]/10 rounded-full blur-3xl" />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="relative w-full max-w-md"
      >
        {/* Card */}
        <div className="bg-[#1C2541] border border-[#3A506B] rounded-3xl overflow-hidden shadow-2xl">
          <div className="h-1.5 bg-gradient-to-r from-[#0B132B] via-[#D4AF37] to-[#0B132B]" />

          <div className="p-10">
            {/* Logo */}
            <div className="flex flex-col items-center mb-10">
              <div className="w-16 h-16 bg-[#D4AF37] rounded-2xl flex items-center justify-center mb-4 shadow-lg shadow-[#D4AF37]/30">
                <TrendingUp className="text-white w-8 h-8" />
              </div>
              <h1 className="text-3xl font-bold text-white">مرحباً مجدداً</h1>
              <p className="text-slate-400 text-sm mt-1">سجّل دخولك إلى FinSight-AI</p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5" dir="rtl">
              {/* Email */}
              <div className="relative">
                <Mail className="absolute right-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                <input
                  id="login-email"
                  type="email"
                  placeholder="البريد الإلكتروني"
                  value={form.email}
                  onChange={e => setForm(f => ({ ...f, email: e.target.value }))}
                  required
                  className="w-full pr-10 pl-4 py-3.5 bg-[#0B132B] border border-[#3A506B] text-white rounded-xl text-sm outline-none focus:ring-2 focus:ring-[#D4AF37] placeholder-slate-500 transition-all"
                />
              </div>

              {/* Password */}
              <div className="relative">
                <Lock className="absolute right-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                <input
                  id="login-password"
                  type={showPassword ? 'text' : 'password'}
                  placeholder="كلمة المرور"
                  value={form.password}
                  onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
                  required
                  className="w-full pr-10 pl-10 py-3.5 bg-[#0B132B] border border-[#3A506B] text-white rounded-xl text-sm outline-none focus:ring-2 focus:ring-[#D4AF37] placeholder-slate-500 transition-all"
                />
                <button
                  type="button"
                  onClick={() => setShowPassword(p => !p)}
                  className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-400 hover:text-[#D4AF37] transition-colors"
                >
                  {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                </button>
              </div>

              {/* Error */}
              {error && (
                <motion.p
                  initial={{ opacity: 0, y: -4 }}
                  animate={{ opacity: 1, y: 0 }}
                  className="text-rose-400 text-sm text-center bg-rose-500/10 py-2.5 px-4 rounded-xl border border-rose-500/20"
                >
                  {error}
                </motion.p>
              )}

              {/* Submit */}
              <button
                id="login-submit"
                type="submit"
                disabled={loading}
                className="w-full py-4 bg-[#D4AF37] hover:bg-[#C5A017] text-white font-bold rounded-xl transition-all shadow-lg shadow-[#D4AF37]/20 flex items-center justify-center gap-2 disabled:opacity-60"
              >
                {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : <ArrowRight className="w-5 h-5" />}
                دخول
              </button>
            </form>

            <p className="text-center text-slate-500 text-sm mt-6">
              ليس لديك حساب؟{' '}
              <Link href="/signup" className="text-[#D4AF37] font-bold hover:underline">
                إنشاء حساب
              </Link>
            </p>
          </div>
        </div>

        <p className="text-center text-slate-600 text-xs mt-6">
          FinSight-AI &copy; 2026 — منصة تحليل السوق المصري
        </p>
      </motion.div>
    </div>
  );
}
