import type { NextConfig } from "next";
import os from "os";

// دالة برمجية بتدخل على كارت الشاشة والشبكات وتسحب كل الأيبيهات الشغالة حالياً
function getAllNetworkIps() {
  const ips: string[] = ['localhost', '127.0.0.1'];
  const interfaces = os.networkInterfaces();
  
  for (const name of Object.keys(interfaces)) {
    const ifaceList = interfaces[name];
    if (ifaceList) {
      for (const iface of ifaceList) {
        // لو الـ IP ده شغال ومش داخلي (يعني مش 127.0.0.1) ضيفه للقائمة
        if (iface.family === 'IPv4' && !iface.internal) {
          ips.push(iface.address);
        }
      }
    }
  }
  return ips;
}

const nextConfig: NextConfig = {
  // هنا بنحط الدالة اللي بتسحب الأيبيهات أوتوماتيك بدل ما نكتبها بإيدنا
  allowedDevOrigins: getAllNetworkIps(),
  
  async rewrites() {
    // استخدم رابط الباك إند من متغيرات البيئة (مهم جداً عند الرفع على Netlify)
    // أو استخدم المحلي لو كنت بتشغله على جهازك
    const apiUrl = process.env.NEXT_PUBLIC_API_URL || 'http://127.0.0.1:8000';
    
    return [
      {
        source: '/api/:path*',
        destination: `${apiUrl}/api/:path*`,
      },
    ];
  },
};

export default nextConfig;
