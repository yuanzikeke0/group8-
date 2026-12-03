# ==========================================
# 文件：merchant_system.py (商家入驻插件)
# 功能：处理商铺入驻、上架商品，并和买家大厅无缝联动
# ==========================================
import random
import database

# 存储所有入驻的商铺信息
# 格式: {"商家ID": {"shop_name": "店铺名", "revenue": 0.0, "my_products": [商品列表]}}
shops_db = {}

def get_all_merchant_products():
    """核心功能：获取所有商家的商品，供买家的 shop.py 调用"""
    res = []
    for s in shops_db.values(): 
        res.extend(s.get("my_products", []))
    return res

def merchant_register():
    """商铺入驻"""
    print("\n--- 🏪 商家入驻 ---")
    mid = input("请输入您的商家账号ID: ").strip()
    if not mid: return
    if mid in shops_db:
        return print("❌ 该商家账号已入驻！")
        
    shop_name = input("请输入您的商铺名称: ").strip()
    shops_db[mid] = {"shop_name": shop_name, "revenue": 0.0, "my_products": []}
    print(f"✅ 恭喜！商铺【{shop_name}】入驻成功！")

def merchant_add_product():
    """商家上架新商品"""
    print("\n--- 📦 商家后台 - 上架商品 ---")
    mid = input("请输入您的商家账号ID: ").strip()
    if mid not in shops_db: 
        return print("❌ 账号不存在，请先在菜单选1入驻！")
    
    name = input("请输入商品名称: ").strip()
    try:
        price = float(input("请输入商品价格: "))
    except ValueError:
        return print("❌ 价格输入错误！")
        
    # 给商家商品分配一个随机 ID (防止和自营的 1,2,3 冲突)
    new_id = random.randint(1000, 9999) 
    
    # 构造商品字典，结构必须和你 database.py 里的自营商品完全一致
    shops_db[mid]["my_products"].append({
        "id": new_id, 
        "name": name, 
        "category": "其他", 
        "price": price, 
        "sales": 0,
        "desc": f"来自第三方商家【{shops_db[mid]['shop_name']}】的优质商品。", 
        "options": ["默认规格"], 
        "certs": ["平台担保交易"]
    })
    print(f"✅ 商品上架成功！商品 ID 为: {new_id}，买家大厅已同步可见。")
