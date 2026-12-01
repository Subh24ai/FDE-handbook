import json, tiktoken
from tokenizers import Tokenizer
from huggingface_hub import hf_hub_download

S = {
 "English": [
  "Your health insurance policy covers hospital room rent up to one percent of the sum insured per day.",
  "Please upload the discharge summary and the final hospital bill to process your reimbursement claim.",
  "A cashless claim is approved only at network hospitals listed by your insurer.",
  "The waiting period for pre-existing diseases is thirty-six months from the policy start date.",
  "Your claim has been sent to an adjuster for review and you will receive an update within seven days."],
 "Hindi": [
  "आपकी स्वास्थ्य बीमा पॉलिसी में अस्पताल के कमरे का किराया प्रतिदिन बीमा राशि के एक प्रतिशत तक कवर होता है।",
  "अपने प्रतिपूर्ति दावे की प्रक्रिया के लिए कृपया डिस्चार्ज सारांश और अस्पताल का अंतिम बिल अपलोड करें।",
  "कैशलेस दावा केवल आपके बीमाकर्ता द्वारा सूचीबद्ध नेटवर्क अस्पतालों में ही स्वीकृत होता है।",
  "पहले से मौजूद बीमारियों के लिए प्रतीक्षा अवधि पॉलिसी शुरू होने की तारीख से छत्तीस महीने है।",
  "आपका दावा समीक्षा के लिए एक एडजस्टर को भेजा गया है और आपको सात दिनों के भीतर अपडेट मिलेगा।"],
 "Marathi": [
  "तुमच्या आरोग्य विमा पॉलिसीमध्ये रुग्णालयाच्या खोलीचे भाडे दररोज विमा रकमेच्या एक टक्क्यापर्यंत संरक्षित आहे.",
  "तुमच्या प्रतिपूर्ती दाव्याच्या प्रक्रियेसाठी कृपया डिस्चार्ज सारांश आणि रुग्णालयाचे अंतिम बिल अपलोड करा.",
  "कॅशलेस दावा फक्त तुमच्या विमा कंपनीने सूचीबद्ध केलेल्या नेटवर्क रुग्णालयांमध्येच मंजूर होतो.",
  "आधीपासून असलेल्या आजारांसाठी प्रतीक्षा कालावधी पॉलिसी सुरू झाल्याच्या तारखेपासून छत्तीस महिने आहे.",
  "तुमचा दावा पुनरावलोकनासाठी एका ॲडजस्टरकडे पाठवला आहे आणि तुम्हाला सात दिवसांत अपडेट मिळेल."],
 "Hinglish": [
  "Aapki health policy mein hospital room rent sum insured ka ek percent per day tak cover hota hai.",
  "Reimbursement claim process karne ke liye discharge summary aur final hospital bill upload kariye.",
  "Cashless claim sirf aapke insurer ki list wale network hospitals mein hi approve hota hai.",
  "Pre-existing bimariyon ke liye waiting period policy start date se chhattis mahine hai.",
  "Aapka claim review ke liye adjuster ko bheja gaya hai aur saat din ke andar update milega."],
}
encoders = {}
for name in ["cl100k_base", "o200k_base"]:
    e = tiktoken.get_encoding(name); encoders[f"tiktoken {name}"] = lambda t, e=e: len(e.encode(t))
for repo in ["Qwen/Qwen2.5-0.5B", "bigscience/bloom-560m", "sarvamai/sarvam-1", "ai4bharat/IndicBERTv2-MLM-only", "google/gemma-3-1b-it"]:
    try:
        tk = Tokenizer.from_file(hf_hub_download(repo, "tokenizer.json"))
        encoders[repo] = lambda t, tk=tk: len(tk.encode(t, add_special_tokens=False).ids)
    except Exception as ex:
        print(f"skip {repo}: {type(ex).__name__}")
rows = {}
for lang, sents in S.items():
    text = " ".join(sents)
    rows[lang] = {"chars": len(text), "bytes": len(text.encode()), **{k: f(text) for k, f in encoders.items()}}
print(json.dumps(rows, ensure_ascii=False, indent=1))
print("\nRatio vs English (tokens):")
for k in encoders:
    print(f"{k:32s}", "  ".join(f"{lang}={rows[lang][k]/rows['English'][k]:.2f}x" for lang in S))
