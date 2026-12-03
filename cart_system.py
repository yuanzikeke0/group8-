# ==========================================
# 文件：cart_system.py (独立购物车插件)
# 功能：每个用户的独立购物车，支持勾选、删减、合并结算
# ==========================================
import json
import os
import database
import merchant_system
import core
import payment

CART_FILE = "carts_data.json" # 购物车数据保存的本地文件名

def load_carts():
    """从本地 JSON 文件读取所有用户的购物车数据"""
    if os.path.exists(CART_FILE):
        try:
            with open(CART_FILE, "r", encoding="utf-8") as f: 
                return json.load(f)
        except:
            return {} # 如果文件损坏，返回空字典
    return {}

def save_carts(carts):
    """将购物车数据保存到本地 JSON 文件"""
    with open(CART_FILE, "w", encoding="utf-8") as f: 
        json.dump(carts, f, ensure_ascii=False, indent=4)

def add_to_cart(uid, pid, spec, qty):
    """将商品加入当前用户的购物车"""
    carts = load_carts()
    if uid not in carts: carts[uid] = [] # 如果该用户没有购物车，初始化空列表
    
    # 检查购物车里是否已经有同款同规格的商品
    for item in carts[uid]:
        if item["id"] == pid and item["spec"] == spec:
            item["qty"] += qty # 如果有，数量累加
            save_carts(carts)
            return print(f"✅ 已添加数量至购物车，当前数量: {item['qty']}")
            
    # 如果没有，作为新条目加入，默认勾选（selected: True）
    carts[uid].append({"id": pid, "spec": spec, "qty": qty, "selected": True})
    save_carts(carts)
    print("✅ 成功加入购物车！")

def view_cart(uid):
    """查看并管理购物车界面"""
    carts = load_carts()
    cart = carts.get(uid, [])
    if not cart: 
        return print("🛒 您的购物车空空如也，快去逛逛吧！")

    # 把所有商品（自营+商家）合并起来，用于查价格和名字
    all_p = database.products + merchant_system.get_all_merchant_products()
    
    # 打印购物车列表
    print("\n--- 🛒 我的购物车 ---")
    for i, item in enumerate(cart):
        p = next((x for x in all_p if x["id"] == item["id"]), None)
        if p: 
            mark = "☑️" if item["selected"] else "⬜" # 显示是否勾选
            print(f"[{i+1}] {mark} {p['name']} (规格:{item['spec']}) x{item['qty']} | 单价: ￥{p['price']}")
        
    c = input("\n请选择操作: 1.勾选/取消 2.删除商品 3.结算勾选商品: ").strip()
    
    if c == "1":
        try:
            idx = int(input("请输入要操作的编号: ")) - 1
            if 0 <= idx < len(cart): 
                cart[idx]["selected"] = not cart[idx]["selected"] # 反转勾选状态
                save_carts(carts)
        except ValueError: pass
    elif c == "2":
        try:
            idx = int(input("请输入要删除的编号: ")) - 1
            if 0 <= idx < len(cart): 
                cart.pop(idx) # 从列表中移除
                save_carts(carts)
        except ValueError: pass
    elif c == "3":
        # 只结算被打上勾选的商品
        selected = [i for i in cart if i["selected"]]
        if not selected: 
            return print("❌ 您未勾选任何商品哦！")
        
        # 计算勾选商品的总原价
        total = sum(next((x for x in all_p if x["id"] == i["id"]), {"price": 0})["price"] * i["qty"] for i in selected)
        
        # 获取用户身份信息，调用核心计算模块算折扣
        u_info = database.user_db.get(uid, {"identity": "adult", "member": "normal"})
        amt = core.calculate_final_total(total, u_info.get("identity", "adult"), u_info.get("member", "normal"))
        
        print(f"\n💰 勾选商品原价总额: ￥{total}")
        print(f"💳 经过折扣计算，应付: ￥{amt}")
        
        # 选择支付方式
        m = input("支付方式(1.支付宝 3.银行卡 5.银联): ")
        m_dict = {"1":"alipay", "3":"bank_card", "5":"unionpay"}
        res = payment.process_payment(m_dict.get(m, "alipay"), amt)
        
        print(f"✅ 结算成功，实付: ￥{res['actual']} ({res['msg']})")
        
        # 生成订单记录
        database.order_db.append({
            "id": len(database.order_db) + 1, 
            "user": uid, 
            "item": f"购物车合并结算({len(selected)}件)", 
            "amount": res['actual'], 
            "reviewed": False
        })
        
        # 结算完成后，把已经买的移除，没勾选的继续留在购物车
        carts[uid] = [i for i in cart if not i["selected"]]
        save_carts(carts)
