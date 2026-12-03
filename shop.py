# ==========================================
# 文件：shop.py
# 功能：商品大厅展示、商品详情资质、用户评价查看
# ==========================================
import database # 导入数据库模块
import cart_system

def browse_products(uid):
    """商品大厅"""
    all_p = database.products 
    print("\n--- 🛍️ 商品大厅 ---")
    for p in all_p: 
        print(f"ID:{p['id']} | {p['name']} | ￥{p['price']}")
        
    try:
        pid = int(input("👉 请输入商品ID查看详情 (输0返回): "))
        if pid != 0: 
            view_product_detail(pid, uid)
    except ValueError:
        pass

def view_product_detail(pid, uid):
    """商品详情页：模拟滑动查看"""
    p = next((x for x in database.products if x["id"] == pid), None)
    if not p: return print("❌ 商品不存在")
    
    # 第一屏：价格
    print(f"\n【{p['name']}】 价格: ￥{p['price']}")
    input("⬇️ 按回车往下滑 (查看厂商资质)...")
    
    # 第二屏：资质
    print(f"\n🛡️ 资质: {', '.join(p['certs'])}")
    input("⬇️ 按回车往下滑 (查看用户评价)...")
    
    # 第三屏：评价
    for r in database.reviews_db.get(pid, []): 
        print(f"⭐ {r['rating']}星: {r['text']}")
        
    # 底部操作区：加入购物车
    if uid and input("\n👉 是否加入购物车? (y/n): ").lower() == 'y':
        spec = input("请选择规格: ").strip()
        if spec in p["options"]:
            qty = int(input("请输入数量: "))
            cart_system.add_to_cart(uid, pid, spec, qty)
