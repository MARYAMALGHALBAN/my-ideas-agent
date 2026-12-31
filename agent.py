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

# 1. البحث في الويب عن أحدث الترندات الربحية مع الاحتفاظ بالروابط
queries = [
    "trending profitable micro SaaS AI startup ideas 2026 2027",
    "افكار مشاريع رقمية مربحة ترند السوق السعودي 2026 2027",
    "trending digital products e-commerce tools Saudi Arabia",
]

research_notes = ""
for q in queries:
    res = tavily.search(query=q, max_results=4)
    for r in res.get("results", []):
        research_notes += (
            f"- العنوان: {r['title']}\n"
            f"  الرابط: {r['url']}\n"
            f"  الملخص: {r['content'][:300]}\n"
        )

# 2. تحليل النتائج باستخدام Gemini وتوليد 10 أفكار مع نسبة وجودها في السوق ورابط مشابه
prompt = f"""
أنت خبير في اكتشاف فرص المشاريع الرقمية والميكرو-SaaS والمنتجات الرقمية الترند القابلة للربح السريع.
بناءً على نتائج البحث التالية (بما فيها الروابط):
{research_notes}

اقترح 10 أفكار مشاريع رقمية مختلفة (جديدة، عملية، ومبنية على الترند الحالي في السوق السعودي أو العالمي)، مع تقييم دقيق لمدى وجود كل مشروع ومنافسيه في السوق.

قواعد مهمة:
- "saturation": نسبة تقديرية لوجود المشروع/المنافسة في السوق من 0% إلى 100% (ويفضّل اختيار أفكار نسبتها منخفضة أو متوسطة).
- "similar_url": إذا كانت نسبة وجود المشروع في السوق عالية (مثلاً 40% أو أكثر)، ضع رابطاً حقيقياً لمشروع أو أداة مماثلة من الروابط أعلاه أو رابط رسمي معروف؛ وإذا كانت النسبة منخفضة جداً ولا يوجد منافس بارز، اتركه نصاً فارغاً "".
- "similar_name": اسم المشروع المماثل إن وجد، أو "" إذا لم يوجد.

أرجع النتيجة بصيغة JSON فقط بدون أي نص إضافي أو علامات ```، بهذا الشكل بالضبط:
[
  {{
    "title": "عنوان الفكرة",
    "desc": "شرح مختصر للفكرة والمشكلة التي تحلها",
    "revenue": "طريقة الربح والتسعير المقترح",
    "cost": "تكلفة البدء (منخفضة / شبه معدومة / متوسطة)",
    "tag": "التصنيف (مثل: SaaS / منتج رقمي / أتمتة / تجارة إلكترونية)",
    "saturation": "35%",
    "similar_name": "اسم مشروع مماثل إن وجد",
    "similar_url": "[https://example.com](https://example.com)"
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
    existing_ideas.insert(0, idea)
    next_id += 1

existing_ideas = existing_ideas[:60]

with open("ideas.json", "w", encoding="utf-8") as f:
    json.dump(existing_ideas, f, ensure_ascii=False, indent=2)

print(f"تمت إضافة {len(new_ideas)} أفكار ترند جديدة مع تقييم المنافسة بنجاح!")
