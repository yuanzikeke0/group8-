# ==========================================
# 文件：member_system.py (会员自动升级插件)
# 功能：根据用户累计消费金额，自动升级会员等级
# ==========================================
import database

# 等级门槛定义（单位：元）
LEVELS = {"normal": 0, "silver": 500, "gold": 1500, "vip": 3000}
# 等级排序，用于比较谁的等级更高
ORDER = ["normal", "silver", "gold", "vip"]

def check_and_upgrade(uid):
    """检查并自动升级会员"""
    if uid not in database.user_db: return
    
    # 1. 计算该用户在订单库里的总消费
    spent = sum(o["amount"] for o in database.order_db if o["user"] == uid)
    
    # 2. 根据总消费判断他应该处于什么等级
    target = "normal"
    if spent >= 3000: target = "vip"
    elif spent >= 1500: target = "gold"
    elif spent >= 500: target = "silver"
    
    # 3. 获取当前实际等级
    curr = database.user_db[uid].get("member", "normal")
    
    # 4. 如果算出来的目标等级比当前等级高，就触发升级！
    if ORDER.index(target) > ORDER.index(curr):
        database.user_db[uid]["member"] = target
        print(f"\n🎉 恭喜！您的累计消费达到 ￥{spent}，自动升级为【{target.upper()}会员】！")
        print(f"✨ 您将在下次购物时享受更高的折扣。")
