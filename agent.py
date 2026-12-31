import os
import json
from datetime import datetime
from tavily import TavilyClient
import google.generativeai as genai

# قراءة المفاتيح من GitHub Secrets بأمان
TAVILY_API_KEY = os.environ["TAVILY_API_KEY"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

tavily = TavilyClient(api_key=TAVILY_API_KEY)
genai.configure(api_key=GEMINI_API_KEY)

# 1. البحث في الويب عن أحدث الترندات الربحية في السوق
queries = [
    "trending profitable micro SaaS AI startup ideas 2026 2027",
    "افكار مشاريع رقمية مربحة ترند السوق السعودي 2026 2027",
    "trending digital products e-commerce tools Saudi Arabia",
]

research_notes = ""
for q in queries:
    res = tavily.search(query=q, max_results=4)
    for r in res.get("results", []):
        research_notes += f"- {r['title']}: {r['content'][:300]}\n"

# 2. تحليل النتائج باستخدام Gemini وتوليد 10 أفكار ترند منظمة بصيغة JSON
prompt = f"""
أنت خبير في اكتشاف فرص المشاريع الرقمية والميكرو-SaaS والمنتجات الرقمية الترند القابلة للربح السريع.
بناءً على نتائج البحث التالية:
{research_notes}

اقترح 10 أفكار مشاريع رقمية مختلفة (جديدة، عملية، ومبنية على الترند الحالي في السوق السعودي أو العالمي)، وأرجع النتيجة بصيغة JSON فقط بدون أي نص إضافي أو علامات ```، بهذا الشكل بالضبط:
[
  {{
    "title": "عنوان الفكرة",
    "desc": "شرح مختصر للفكرة والمشكلة التي تحلها",
    "revenue": "طريقة الربح والتسعير المقترح",
    "cost": "تكلفة البدء (منخفضة / شبه معدومة / متوسطة)",
    "tag": "التصنيف (مثل: SaaS / منتج رقمي / أتمتة / تجارة إلكترونية)"
  }}
]
"""

model = genai.GenerativeModel("gemini-3.5-flash-lite")
response = model.generate_content(
    prompt,
    generation_config={"response_mime_type": "application/json"}
)
text = response.text.strip().replace("```json", "").replace("```", "").strip()
new_ideas = json.loads(text, strict=False)

# 3. تحديث ملف ideas.json
with open("ideas.json", "r", encoding="utf-8") as f:
    existing_ideas = json.load(f)

today = datetime.now().strftime("%Y-%m-%d")
next_id = max([i.get("id", 0) for i in existing_ideas], default=0) + 1

for idea in new_ideas:
    idea["id"] = next_id
    idea["date"] = today
    existing_ideas.insert(0, idea)  # إضافة الأحدث في البداية
    next_id += 1

# الاحتفاظ بآخر 60 فكرة فقط حتى لا يكبر الملف
existing_ideas = existing_ideas[:60]

with open("ideas.json", "w", encoding="utf-8") as f:
    json.dump(existing_ideas, f, ensure_ascii=False, indent=2)

print(f"تمت إضافة {len(new_ideas)} أفكار ترند جديدة بنجاح!")
