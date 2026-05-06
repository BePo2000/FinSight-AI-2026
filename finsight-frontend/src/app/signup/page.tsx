'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import Link from 'next/link';
import { motion } from 'motion/react';
import { TrendingUp, Mail, Lock, User, Phone, Eye, EyeOff, Loader2, CheckCircle } from 'lucide-react';

export default function SignupPage() {
  const router = useRouter();
  const [form, setForm] = useState({ full_name: '', email: '', password: '', phone: '' });
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');

    try {
      const res = await fetch('/api/users/register', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(form),
      });
      const data = await res.json();

      if (!res.ok) {
        setError(data.detail || 'حدث خطأ أثناء إنشاء الحساب');
        return;
      }

      setSuccess(true);
      setTimeout(() => router.push('/login'), 2000);
    } catch {
      setError('خطأ في الاتصال بالشبكة');
    } finally {
      setLoading(false);
    }
  };

  const inputClass = 'w-full pr-10 pl-4 py-3.5 bg-[#0B132B] border border-[#3A506B] text-white rounded-xl text-sm outline-none focus:ring-2 focus:ring-[#D4AF37] placeholder-slate-500 transition-all';

  return (
    <div className="min-h-screen bg-[#0B132B] flex items-center justify-center p-4">
      <div className="absolute inset-0 overflow-hidden pointer-events-none">
        <div className="absolute top-1/3 left-1/2 -translate-x-1/2 w-96 h-96 bg-[#D4AF37]/8 rounded-full blur-3xl" />
      </div>

      <motion.div
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="relative w-full max-w-md"
      >
        <div className="bg-[#1C2541] border border-[#3A506B] rounded-3xl overflow-hidden shadow-2xl">
          <div className="h-1.5 bg-gradient-to-r from-[#0B132B] via-[#D4AF37] to-[#0B132B]" />

          <div className="p-10">
            {/* Logo */}
            <div className="flex flex-col items-center mb-8">
              <div className="w-16 h-16 bg-[#D4AF37] rounded-2xl flex items-center justify-center mb-4 shadow-lg shadow-[#D4AF37]/30">
                <TrendingUp className="text-white w-8 h-8" />
              </div>
              <h1 className="text-3xl font-bold text-white">إنشاء حساب</h1>
              <p className="text-slate-400 text-sm mt-1">انضم إلى FinSight-AI</p>
            </div>

            {/* Success State */}
            {success ? (
              <motion.div
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                className="flex flex-col items-center py-8 gap-4"
              >
                <CheckCircle className="w-16 h-16 text-emerald-400" />
                <p className="text-white text-lg font-bold">تم إنشاء الحساب بنجاح!</p>
                <p className="text-slate-400 text-sm">جاري تحويلك لصفحة تسجيل الدخول...</p>
              </motion.div>
            ) : (
              <form onSubmit={handleSubmit} className="space-y-4" dir="rtl">
                {/* Full Name */}
                <div className="relative">
                  <User className="absolute right-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                  <input
                    id="signup-name"
                    type="text"
                    placeholder="الاسم الكامل"
                    value={form.full_name}
                    onChange={e => setForm(f => ({ ...f, full_name: e.target.value }))}
                    required
                    className={inputClass}
                  />
                </div>

                {/* Email */}
                <div className="relative">
                  <Mail className="absolute right-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                  <input
                    id="signup-email"
                    type="email"
                    placeholder="البريد الإلكتروني"
                    value={form.email}
                    onChange={e => setForm(f => ({ ...f, email: e.target.value }))}
                    required
                    className={inputClass}
                  />
                </div>

                {/* Phone */}
                <div className="relative">
                  <Phone className="absolute right-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                  <input
                    id="signup-phone"
                    type="tel"
                    placeholder="رقم الهاتف (اختياري)"
                    value={form.phone}
                    onChange={e => setForm(f => ({ ...f, phone: e.target.value }))}
                    className={inputClass}
                  />
                </div>

                {/* Password */}
                <div className="relative">
                  <Lock className="absolute right-3.5 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-400" />
                  <input
                    id="signup-password"
                    type={showPassword ? 'text' : 'password'}
                    placeholder="كلمة المرور (6 أحرف على الأقل)"
                    value={form.password}
                    onChange={e => setForm(f => ({ ...f, password: e.target.value }))}
                    required
                    minLength={6}
                    className={inputClass + ' pl-10'}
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
                  id="signup-submit"
                  type="submit"
                  disabled={loading}
                  className="w-full py-4 bg-[#D4AF37] hover:bg-[#C5A017] text-white font-bold rounded-xl transition-all shadow-lg shadow-[#D4AF37]/20 flex items-center justify-center gap-2 disabled:opacity-60 mt-2"
                >
                  {loading ? <Loader2 className="w-5 h-5 animate-spin" /> : null}
                  إنشاء الحساب
                </button>
              </form>
            )}

            <p className="text-center text-slate-500 text-sm mt-6">
              لديك حساب بالفعل؟{' '}
              <Link href="/login" className="text-[#D4AF37] font-bold hover:underline">
                تسجيل الدخول
              </Link>
            </p>
          </div>
        </div>
      </motion.div>
    </div>
  );
}
