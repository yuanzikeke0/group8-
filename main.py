# ==========================================
# 文件：main.py
# 功能：主控台系统，串联所有模块，处理用户的一切交互
# ==========================================
import os
import time
import database, auth, shop, cart_system, member_system, merchant_system

def clear(): 
    os.system('cls' if os.name == 'nt' else 'clear')

def run():
    # 启动时尝试自动登录
    current_user = auth.get_saved_session()
    if current_user:
        print(f"✨ 欢迎回来，{current_user}！(已自动登录)")
        time.sleep(1)
        
    try:
        while True:
            clear()
            status = f"已登录: {current_user}" if current_user else "未登录"
            
            # 极简菜单设计
            print("╔════════════════════════════════════════╗")
            print(f"║ 🛒 第八组电商系统    [{status.ljust(16)}] ║")
            print("╠════════════════════════════════════════╣")
            print("║  1. 🛍️  浏览商品大厅                   ║")
            print("║  2. 🔍  智能商品搜索                   ║")
            print("║  3. 👤  账号中心 (登录/注册/找回密码)  ║")
            print("║  4. 🛒  我的购物车 (勾选结算)          ║")
            print("║  5. 🏪  商家入驻 / 商家后台            ║")
            print("║  6. 👑  个人会员中心                   ║")
            print("║  7. 🚪  退出当前登录                   ║")
            print("╚════════════════════════════════════════╝")
            print("💡 提示: 输入 q 并回车，或按 Ctrl+C 直接关闭系统")
            
            c = input("👉 请输入功能编号: ").strip()
            
            if c.lower() in ['q', 'exit']: break
            
            # 路由分发
            if c == "1": 
                shop.browse_products(current_user)
            elif c == "2": 
                shop.smart_search(current_user)
            elif c == "3":
                if current_user: 
                    print("✅ 您已经登录了")
                else:
                    print("\n1.密码登录 2.注册 3.忘记密码 4.手机验证码登录 5.微信登录")
                    sub = input("👉 请选择: ").strip()
                    res = None
                    if sub == "1": res = auth.login()
                    elif sub == "2": auth.register_account()
                    elif sub == "3": auth.forgot_password()
                    elif sub == "4": res = auth.login_by_phone()
                    elif sub == "5": res = auth.login_by_third_party("微信")
                    
                    if res and isinstance(res, str):
                        current_user = res
                        auth.save_session(current_user) # 记住登录
                        if not database.user_db[current_user]["preferences"]: 
                            auth.set_preferences(current_user)
            elif c == "4":
                if current_user: cart_system.view_cart(current_user)
                else: print("❌ 请先登录")
            elif c == "5":
                print("1.商家入驻 2.上架商品")
                if input("👉 选择: ") == "1": merchant_system.merchant_register()
                else: merchant_system.merchant_add_product()
            elif c == "6":
                if current_user: 
                    member_system.check_and_upgrade(current_user)
                    print(f"👑 当前等级: {database.user_db[current_user]['member']}")
                else: print("❌ 请先登录")
            elif c == "7":
                auth.clear_session()
                current_user = None
                print("✅ 已安全退出登录")
                
            if c != "1": input("\n按回车键返回主菜单...")
            
    except KeyboardInterrupt:
        print("\n\n👋 窗口已关闭，感谢使用。")
