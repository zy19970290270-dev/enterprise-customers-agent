# customer_followup_agent.py
# 企业客户跟进全流程自动化 Agent 完整代码
import json
import datetime
from typing import Dict, List

# ====================== 模拟CRM系统 ======================
class CRM:
    def __init__(self):
        self.customers = {}

    def update_customer(self, customer_id: str, data: Dict):
        if customer_id not in self.customers:
            self.customers[customer_id] = {}
        self.customers[customer_id].update(data)

    def get_customer(self, customer_id: str) -> Dict:
        return self.customers.get(customer_id, {})

    def list_high_risk_customers(self) -> List[Dict]:
        risk = []
        for cid, info in self.customers.items():
            if info.get("intention_level") == "高" and info.get("last_followup_days") > 3:
                risk.append({"id": cid, **info})
        return risk

# ====================== 沟通记录Agent ======================
class CommunicationRecordAgent:
    def analyze(self, dialogue_text: str) -> Dict:
        result = {
            "has_intent": False,
            "needs": [],
            "budget": "未知",
            "timeline": "未知",
            "key_points": []
        }

        if "感兴趣" in dialogue_text or "考虑合作" in dialogue_text:
            result["has_intent"] = True
            result["key_points"].append("客户表达合作意向")

        if "价格" in dialogue_text or "预算" in dialogue_text:
            result["budget"] = "已提及"
            result["key_points"].append("客户关注预算")

        if "下周" in dialogue_text or "尽快" in dialogue_text:
            result["timeline"] = "1周内"
            result["key_points"].append("客户希望尽快推进")

        if "产品功能" in dialogue_text or "怎么使用" in dialogue_text:
            result["needs"].append("产品功能咨询")
            result["key_points"].append("咨询产品功能")

        return result

# ====================== 客户画像Agent ======================
class CustomerProfileAgent:
    def generate_profile(self, comm_result: Dict, follow_days: int) -> Dict:
        if comm_result["has_intent"] and len(comm_result["needs"]) > 0:
            intention = "高"
        elif comm_result["has_intent"]:
            intention = "中"
        else:
            intention = "低"

        if follow_days == 0:
            stage = "初次接触"
        elif intention == "高":
            stage = "意向洽谈"
        else:
            stage = "持续培育"

        return {
            "intention_level": intention,
            "stage": stage,
            "last_followup_days": follow_days,
            "tags": comm_result["needs"] + [intention + "意向"]
        }

# ====================== 跟进策略Agent ======================
class FollowupStrategyAgent:
    def generate_plan(self, profile: Dict, comm_result: Dict) -> Dict:
        intention = profile["intention_level"]
        stage = profile["stage"]

        if intention == "高":
            script = f"""您好！看到您对我们产品非常感兴趣，
我们可为您提供【{comm_result['needs'][0]}】专项方案，
建议明天安排15分钟演示，您看方便吗？"""
            priority = "紧急"
            follow_time = (datetime.datetime.now() + datetime.timedelta(days=1)).strftime("%Y-%m-%d %H:%M")
        elif intention == "中":
            script = "您好！感谢您的咨询，我发您产品资料，有任何问题随时联系~"
            priority = "常规"
            follow_time = (datetime.datetime.now() + datetime.timedelta(days=3)).strftime("%Y-%m-%d %H:%M")
        else:
            script = "您好，保持联系，后续有需求可随时咨询我们。"
            priority = "低"
            follow_time = (datetime.datetime.now() + datetime.timedelta(days=7)).strftime("%Y-%m-%d %H:%M")

        return {
            "followup_script": script,
            "priority": priority,
            "next_followup_time": follow_time,
            "reminder": f"【{priority}】{stage}客户需跟进"
        }

# ====================== 总控系统 ======================
class CustomerFollowupAutomationSystem:
    def __init__(self):
        self.crm = CRM()
        self.comm_agent = CommunicationRecordAgent()
        self.profile_agent = CustomerProfileAgent()
        self.strategy_agent = FollowupStrategyAgent()

    def run_followup(self, customer_id: str, dialogue: str, last_followup_days: int):
        print(f"===== 开始处理客户 {customer_id} =====")
        comm_result = self.comm_agent.analyze(dialogue)
        print("✅ 沟通记录解析完成")

        profile = self.profile_agent.generate_profile(comm_result, last_followup_days)
        print("✅ 客户画像生成完成")

        strategy = self.strategy_agent.generate_plan(profile, comm_result)
        print("✅ 跟进策略生成完成")

        self.crm.update_customer(customer_id, {
            "dialogue": dialogue,
            **comm_result,
            **profile,
            **strategy
        })

        print("\n===== 客户跟进自动化报告 =====")
        print(json.dumps(self.crm.get_customer(customer_id), ensure_ascii=False, indent=2))

        risk_list = self.crm.list_high_risk_customers()
        if risk_list:
            print(f"\n⚠️  高意向未跟进预警：{len(risk_list)} 个客户")
            for c in risk_list:
                print(f" - {c['id']} | 意向：{c['intention_level']} | 已{c['last_followup_days']}天未跟进")

# ====================== 运行入口 ======================
if __name__ == "__main__":
    system = CustomerFollowupAutomationSystem()

    # 测试对话
    test_dialogue = """
    客户：你们的产品功能怎么样？我感兴趣，想考虑合作，预算没问题，希望下周能尽快演示。
    销售：我们可以为您提供完整方案。
    """

    # 执行
    system.run_followup("C001", test_dialogue, 0)

    # 模拟预警客户
    system.crm.update_customer("C002", {
        "intention_level": "高",
        "last_followup_days": 4
    })

    system.run_followup("C003", "客户说再考虑一下", 2)