# YouTube auto-upload setup (বাংলা)

এই repository-র documentary workflow ভিডিও রেন্ডার শেষ হলে YouTube-এ **Unlisted** হিসেবে আপলোড করার চেষ্টা করবে। এর জন্য Google OAuth অনুমতি একবার সেট করতে হবে। কোনো পাসওয়ার্ড, cookie বা token চ্যাটে পাঠাবেন না।

## 1. Google Cloud প্রস্তুত করুন
1. https://console.cloud.google.com/ খুলে একটি project তৈরি/নির্বাচন করুন।
2. **APIs & Services → Library** থেকে **YouTube Data API v3** Enable করুন।
3. **Google Auth Platform / OAuth consent screen**-এ app configure করুন। নিজের Google account-কে Test user হিসেবে যোগ করুন।
4. **Clients → Create client → Desktop app** নির্বাচন করে OAuth Client তৈরি করুন।
5. JSON ফাইলটি ডাউনলোড করুন। এটি নিরাপদে রাখুন; এখানে client secret আছে।

## 2. নিজের কম্পিউটারে YouTube অনুমতি নিন
Repository ZIP ডাউনলোড করে Extract করুন। Python ইনস্টল থাকলে সেই ফোল্ডারে Command Prompt খুলে চালান:

```powershell
py -m pip install google-auth-oauthlib
py src/authorize_youtube.py --client-secrets "C:\path\to\downloaded-client-secret.json"
```

ব্রাউজারে YouTube চ্যানেলের মালিক Google account দিয়ে sign in করে অনুমতি দিন। Command Prompt-এ একটি refresh token দেখাবে। সেটি কপি করুন। Token কাউকে পাঠাবেন না।

## 3. GitHub Actions Secrets যোগ করুন
Repository → **Settings → Secrets and variables → Actions → New repository secret**-এ গিয়ে দুটি secret তৈরি করুন:

- `YOUTUBE_CLIENT_SECRET_JSON` — Google Cloud থেকে ডাউনলোড করা JSON ফাইলের সম্পূর্ণ text content
- `YOUTUBE_REFRESH_TOKEN` — আগের ধাপে পাওয়া refresh token

আগে থেকে থাকা Muse secrets মুছবেন বা পরিবর্তন করবেন না।

## 4. Workflow চালান
Actions → **Build first Bangla documentary with Muse AI** → **Run workflow**।

সফল হলে workflow log-এ `UPLOAD_SUCCESS` এবং YouTube video link দেখা যাবে। প্রথম আপলোড **Unlisted** থাকবে; পরে visibility পরিবর্তন করা যাবে।

## গুরুত্বপূর্ণ
- OAuth consent screen যদি **Testing** অবস্থায় থাকে, Google-এর নিয়মে refresh token ৭ দিন পর expire হতে পারে। দীর্ঘমেয়াদি automation-এর জন্য app publishing/verification status ও Google-এর YouTube API policy অনুযায়ী সেটআপ সম্পন্ন করতে হবে।
- এই workflow এখন প্রথম documentary-টি তৈরি করে আপলোড করে। প্রতিদিন নিজে topic বেছে নিয়ে নতুন ভিডিও তৈরি ও scheduled publishing এখনো আলাদা কাজ।
- YouTube upload API access/verification এবং quota Google-এর নিয়ন্ত্রণে।
