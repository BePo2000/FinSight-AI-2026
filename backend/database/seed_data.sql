-- =====================================================================
-- FinSight-AI | بيانات تجريبية أولية (Seed Data)
-- الغرض: إدخال البيانات الأساسية للسوق المصري
-- =====================================================================

USE finsight_ai_db;

-- =====================================================================
-- إدخال الأصول المالية للسوق المصري
-- =====================================================================

-- ==================== أولاً: الذهب في مصر ====================
-- كل عيارات الذهب بالجنيه المصري للجرام الواحد
INSERT IGNORE INTO assets (symbol, name_ar, name_en, asset_type, unit, is_active, display_order) VALUES
('GOLD_24K','ذهب عيار 24','Gold 24 Karat','Gold','جنيه/جرام',1,1),
('GOLD_21K','ذهب عيار 21','Gold 21 Karat','Gold','جنيه/جرام',1,2),
('GOLD_18K','ذهب عيار 18','Gold 18 Karat','Gold','جنيه/جرام',1,3),
('GOLD_14K','ذهب عيار 14','Gold 14 Karat','Gold','جنيه/جرام',1,4),
('GOLD_POUND','الجنيه الذهب','Gold Pound','Gold','جنيه مصري',1,5),
('GOLD_OUNCE','أوقية الذهب','Gold Ounce (Global)','Gold','دولار/أوقية',1,6);

-- ==================== ثانياً: العملات ====================
INSERT IGNORE INTO assets (symbol, name_ar, name_en, asset_type, unit, is_active, display_order) VALUES
('USD_EGP','الدولار الأمريكي','US Dollar','Currency','جنيه/دولار',1,10),
('EUR_EGP','اليورو','Euro','Currency','جنيه/يورو',1,11),
('GBP_EGP','الجنيه الإسترليني','British Pound','Currency','جنيه/إسترليني',1,12),
('SAR_EGP','الريال السعودي','Saudi Riyal','Currency','جنيه/ريال',1,13),
('AED_EGP','الدرهم الإماراتي','UAE Dirham','Currency','جنيه/درهم',1,14),
('KWD_EGP','الدينار الكويتي','Kuwaiti Dinar','Currency','جنيه/دينار',1,15),
('JPY_EGP','الين الياباني','Japanese Yen','Currency','جنيه/100 ين',1,16),
('CHF_EGP','الفرنك السويسري','Swiss Franc','Currency','جنيه/فرنك',1,17),
('CAD_EGP','الدولار الكندي','Canadian Dollar','Currency','جنيه/دولار كندي',1,18),
('TRY_EGP','الليرة التركية','Turkish Lira','Currency','جنيه/ليرة',1,19),
('QAR_EGP','الريال القطري','Qatari Riyal','Currency','جنيه/ريال',1,20),
('BHD_EGP','الدينار البحريني','Bahraini Dinar','Currency','جنيه/دينار',1,21),
('OMR_EGP','الريال العُماني','Omani Rial','Currency','جنيه/ريال',1,22),
('JOD_EGP','الدينار الأردني','Jordanian Dinar','Currency','جنيه/دينار',1,23);

-- ==================== الأسهم ====================
INSERT IGNORE INTO assets (symbol, name_ar, name_en, asset_type, unit, is_active, display_order) VALUES
('COMI.CA','البنك التجاري الدولي (CIB)','Commercial International Bank','Stock','جنيه/سهم',1,30);

-- ==================== IDs ====================
SET @gold_24_id = (SELECT id FROM assets WHERE symbol='GOLD_24K');
SET @usd_egp_id = (SELECT id FROM assets WHERE symbol='USD_EGP');
SET @cib_id = (SELECT id FROM assets WHERE symbol='COMI.CA');

-- ==================== market data ====================
INSERT IGNORE INTO market_data (asset_id, price_date, open_price, high_price, low_price, close_price, volume, change_amount, change_percent) VALUES
(@gold_24_id,'2026-04-13',4850,4880,4830,4870,0,20,0.41);

-- ==================== news ====================
INSERT IGNORE INTO finance_news (title, summary, source, url, category, sentiment, published_at) VALUES
('خبر تجريبي','تفاصيل','source','url','عام','positive','2026-04-19 10:00:00');

-- ==================== users ====================
INSERT IGNORE INTO users (full_name, email, password_hash, phone, role) VALUES
('مدير','admin@finsight-ai.com','hash','01000000000','admin');

-- ==================== watchlist ====================
INSERT IGNORE INTO watchlist (user_id, asset_id) VALUES
(1, @gold_24_id);

-- ==================== alerts ====================
INSERT IGNORE INTO alerts (user_id, asset_id, target_price, condition_type) VALUES
(1, @gold_24_id, 5100, 'above');