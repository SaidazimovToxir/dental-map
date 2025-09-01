# TEST SKRIPT - Bu kodni terminal orqali ishga tushirib ko'ring

import asyncio
from app.config.database import get_db_session
from app.core.services.notification_service import NotificationService
from app.core.services.admin_service import AdminService

def test_admin_notification():
    """Admin notification tizimini test qilish"""
    print("🧪 Admin notification tizimini test qilish...")
    
    try:
        with get_db_session() as db:
            # Admin service
            admin_service = AdminService(db)
            notification_service = NotificationService(db)
            
            # Barcha active adminlarni olish
            active_admins = admin_service.get_active_admins()
            
            if not active_admins:
                print("❌ Hech qanday active admin topilmadi!")
                return False
            
            print(f"✅ {len(active_admins)} ta active admin topildi:")
            for admin in active_admins:
                print(f"   - ID: {admin.id}, Telegram ID: {admin.telegram_id}, Ism: {admin.first_name}")
            
            # Test notification yaratish va yuborish
            print("\n📤 Test notification yuborish...")
            
            success_count = 0
            for admin in active_admins:
                try:
                    # Instant notification yuborish
                    success = notification_service.send_instant_admin_notification(
                        admin_id=admin.id,
                        title="🧪 Test Notification",
                        message=(
                            f"Salom {admin.first_name}!\n\n"
                            f"Bu admin notification tizimining test xabari.\n"
                            f"Agar bu xabarni olsangiz, tizim to'g'ri ishlayapti! ✅\n\n"
                            f"Vaqt: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                        )
                    )
                    
                    if success:
                        print(f"   ✅ {admin.first_name} ga yuborildi")
                        success_count += 1
                    else:
                        print(f"   ❌ {admin.first_name} ga yuborilmadi")
                        
                except Exception as e:
                    print(f"   ❌ {admin.first_name} ga xato: {e}")
            
            print(f"\n📊 Natija: {success_count}/{len(active_admins)} ta admin ga yuborildi")
            return success_count > 0
            
    except Exception as e:
        print(f"❌ Test xatosi: {e}")
        return False

def test_dentist_notification_flow():
    """Doktor ro'yxatdan o'tish notification jarayonini test qilish"""
    print("🦷 Doktor notification jarayonini test qilish...")
    
    try:
        with get_db_session() as db:
            from app.core.services.dentist_service import DentistService
            notification_service = NotificationService(db)
            dentist_service = DentistService(db)
            
            # Birinchi dentistni olish (test uchun)
            dentists = dentist_service.get_all()
            if not dentists:
                print("❌ Test uchun dentist topilmadi!")
                return False
            
            test_dentist = dentists[0]
            print(f"📋 Test dentist: {test_dentist.full_name}")
            
            # Admin notification yaratish
            notifications = notification_service.notify_admins_new_dentist(test_dentist)
            
            print(f"✅ {len(notifications)} ta admin notification yaratildi")
            
            # Notification larning yuborilishini kuzatish
            import time
            print("⏳ 30 soniya kutish (scheduler notification larni yuborishi uchun)...")
            time.sleep(30)
            
            # Yuborilgan notification larni tekshirish
            sent_count = 0
            for notification in notifications:
                notification_service.refresh(notification)  # DB dan yangi holat
                if notification.status.value == 'sent':
                    sent_count += 1
                    print(f"   ✅ Notification {notification.id} yuborildi")
                else:
                    print(f"   ⏳ Notification {notification.id} holati: {notification.status.value}")
            
            print(f"📊 Natija: {sent_count}/{len(notifications)} ta notification yuborildi")
            return sent_count > 0
            
    except Exception as e:
        print(f"❌ Test xatosi: {e}")
        return False

if __name__ == "__main__":
    from datetime import datetime
    
    print("🚀 Admin notification tizimi test dasturi")
    print("=" * 50)
    
    # Test 1: Oddiy admin notification
    print("\n1️⃣ TEST 1: Admin notification test")
    test1_success = test_admin_notification()
    
    # Test 2: Doktor notification jarayoni
    print("\n2️⃣ TEST 2: Doktor notification jarayoni test")  
    test2_success = test_dentist_notification_flow()
    
    # Yakuniy natija
    print("\n" + "=" * 50)
    print("🏁 YAKUNIY NATIJA:")
    print(f"   Test 1 (Admin notification): {'✅ SUCCESS' if test1_success else '❌ FAILED'}")
    print(f"   Test 2 (Doktor notification): {'✅ SUCCESS' if test2_success else '❌ FAILED'}")
    
    if test1_success and test2_success:
        print("\n🎉 Barcha testlar muvaffaqiyatli! Notification tizimi ishlaydi.")
    else:
        print("\n⚠️  Ba'zi testlar muvaffaqiyatsiz. Kodni tekshiring.")

# Terminal dan ishga tushirish:
# cd your_project_directory
# python -c "
# import sys
# sys.path.append('.')
# from test_admin_notification import test_admin_notification
# test_admin_notification()
# "