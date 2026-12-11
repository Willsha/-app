# 🍳 我的小廚房

一個人用的食譜本。可以加到 iPhone 主畫面，用起來就像一般 App（不需要 App Store、不需要 Mac）。

- **📖 食譜**：儲存常做的菜（照片、食材、步驟），還有「推薦食譜庫」可以一鍵加入。
- **🔥 做菜模式**：一步一步看，做菜時螢幕不會暗掉；步驟裡寫「燉 20 分鐘」「半小時」會變成計時器按鈕。
- **📝 做菜紀錄**：做完按「完成 🎉」或「✅ 今天做了這道」，就會記一筆，還可以給自己打星星、寫心得；菜單上會顯示「我的最愛 Top 5」和每道菜「做過幾次」。
- **🎲 今天吃什麼**：選擇困難時抽一道菜，可以只抽「還沒做過」或「高評分」的。
- **📅 一週菜單**：規劃每天吃什麼。
- **🛒 買菜清單**：根據未來 7 天的一週菜單自動整理食材，也可以自己加要買的東西；買好的會收進「已買」。
- **🧊 家裡存貨**：記錄冷藏、冷凍、常溫、調味料有什麼；買菜清單會自動扣掉家裡已經有的。
- **⏰ 過期提醒**：存貨可以填到期日，快過期時菜單頁會提醒，還會列出可以用它做的菜；也可以設定每天發通知（見第 4、5 節）。
- **📸 料理相簿**：做好菜拍一張；還沒有封面的菜會自動用第一張當封面。
- **⚖️ 份量換算**、**🏷️ 自訂分類**、**✅ 備料和步驟打勾**。

## 檔案

| 檔案 | 用途 |
| --- | --- |
| `index.html` / `styles.css` / `app.js` | App 本體 |
| `store.js` | 資料存取（本機模式或 Firebase 雲端同步） |
| `timers.js` | 做菜計時器（從步驟文字找出時間） |
| `push.js` / `worker/push-worker.js` | 通知（App 端 / Cloudflare Worker） |
| `config.js` | Firebase 設定（選填） |
| `sw.js` / `manifest.webmanifest` / `icons/` | 讓 iPhone 可以加到主畫面、離線也能開 |

沒有任何建置步驟，全部都是純 HTML/CSS/JS。

---

## 1. 把 App 放上網（GitHub Pages，免費）

1. 把這個分支合併到 `main`。
2. 到 GitHub 儲存庫 → **Settings** → **Pages**。
3. **Source** 選 **Deploy from a branch**，Branch 選 `main`、資料夾選 `/ (root)`，按 **Save**。
4. 等一兩分鐘，網址會是 `https://<你的帳號>.github.io/-app/`。

> 免費帳號的 GitHub Pages 需要儲存庫是 **Public**。如果不想公開程式碼，也可以把整個資料夾拖到 [Netlify Drop](https://app.netlify.com/drop) 或 Cloudflare Pages，一樣免費。
> （公開的只有程式碼，你的食譜和紀錄存在手機或 Firebase，不會出現在 GitHub 上。）

## 2. 加到 iPhone 主畫面

1. 用 **Safari** 打開上面的網址。
2. 點下方的 **分享** 按鈕 → **加入主畫面**。
3. 主畫面會出現「小廚房」圖示，之後從這裡打開。

## 3. 雲端同步（Firebase，免費，約 5 分鐘）

不設定的話，App 是 **本機模式**：資料只存在這支手機上。想在手機、平板、電腦都看到同一份菜單，或想要雲端備份，請設定 Firebase：

1. 到 <https://console.firebase.google.com> 用 Google 帳號登入，**新增專案**（名稱隨意，Google Analytics 可以關掉）。
2. 左側選單 **Build → Firestore Database** → **建立資料庫** → 位置選 `asia-east1`（台灣）或離你近的 → 選 **正式版模式（production mode）**。
3. Firestore 的 **規則（Rules）** 分頁，整段換成下面這段，按 **發布**：

   ```
   rules_version = '2';
   service cloud.firestore {
     match /databases/{database}/documents {
       match /kitchens/{kitchenId}/{document=**} {
         allow read, write: if kitchenId.size() >= 14;
       }
     }
   }
   ```

   意思是：只有知道「廚房代碼」的人才能讀寫那個廚房的資料。代碼是隨機產生的，別人猜不到——不要把代碼公開貼出去就好。

4. 回到 **專案總覽**（齒輪 ⚙️ → **專案設定**）→ 下方 **你的應用程式** → 點 **`</>`（網頁）** 圖示註冊一個網頁應用程式（不用勾 Hosting）。
5. 它會顯示一段 `firebaseConfig = { apiKey: ..., ... }`，把裡面的值貼到 `config.js` 對應的欄位，commit 並推上 `main`。
6. 在你的手機打開 App → **設定** → **建立新廚房**。畫面會顯示一組像 `ab3k-9xqz-m2pt` 的代碼（你手機上原本的食譜會一起上傳）。
7. 其他裝置打開 App → **設定** → 輸入同一組代碼 → **加入**，就會看到同一份菜單。

> Firebase 的免費方案（Spark）每天有 5 萬次讀取、2 萬次寫入，一個人用非常夠。

## 4. 通知（選填，約 10 分鐘，免費）

iPhone 要 **iOS 16.4 以上**，而且要從**主畫面的圖示**打開小廚房才收得到通知。
通知需要一個小伺服器幫忙轉送，用 Cloudflare Workers 的免費方案就夠了。

1. 到 <https://dash.cloudflare.com/sign-up> 註冊（免費）。
2. 左側選 **Workers & Pages** → **Create** → **Create Worker**（或「Start with Hello World」）→ 名稱例如 `kitchen-push` → **Deploy**。
3. 部署完按 **Edit code**，把編輯器裡的程式**全部刪掉**，換成這個儲存庫的 [`worker/push-worker.js`](worker/push-worker.js) 的內容 → **Deploy**。
4. 用手機打開 **https://willsha.github.io/-app/tools/keys.html** → **產生金鑰**。金鑰是在你手機上產生的，不會傳到任何地方。
5. 回到這個 Worker 的頁面 → **Settings** → **Variables and Secrets** → **Add**：
   - Type 選 **Secret**
   - Variable name：`VAPID_PRIVATE_JWK`
   - Value：貼上產生器的 **① 私鑰**（不要傳給別人，也不要放進 GitHub）
   - 按 **Deploy / Save**
6. 用瀏覽器打開 Worker 的網址（像 `https://kitchen-push.xxx.workers.dev`），看到「小廚房通知伺服器運作中 ✅」就成功了。
7. 把 Worker 的網址填進 `config.js` 的 `push.server`、產生器的 **② 公鑰**填進 `push.publicKey`，推上 `main`。
8. 打開小廚房 → 左上角 ⚙️ **設定** → **🔔 通知** → **開啟通知** → 允許。可以按「傳測試通知」試試看。

> `config.js` 裡的 `push.publicKey` 要和 Worker 的私鑰是同一組。如果要換新的金鑰，兩邊都要換，手機也要重新按一次「開啟通知」。

## 5. 每天的過期提醒通知（選填，約 5 分鐘）

要先完成第 4 節的通知設定。每支手機可以在 App 的 **設定 → 🔔 通知** 裡自己選「幾點收到」，時間跟著手機所在地的時區（出國、搬家會自動調整）。

1. 把 Cloudflare Worker 的程式**換成最新版**：打開 Worker → **Edit code** → 全部刪掉，貼上 [`worker/push-worker.js`](worker/push-worker.js) 的最新內容 → **Deploy**。
   如果編輯器顯示「Only the latest version of your Worker can be edited」，就從上方的版本選單選最新的版本。
2. Worker 的 **Settings → Variables and Secrets** → **Add**：Key 填 `KITCHEN_ID`，Value 填你的**廚房代碼**（App 設定頁看得到），**勾 Secret** → **Add variable and deploy**。
   （可選）`TIMEZONE`：舊版 App 沒回報時區的手機用這個時區，例如 `Europe/London`。
3. Worker 的 **Settings → Trigger Events** → **Add** → **Cron Triggers** → 填 `0 * * * *`（**每小時**執行一次）→ 儲存。
   Worker 每到整點會檢查「現在是不是你設定的提醒時間」，到了才通知。
4. 測試：App 的「家裡存貨」頁最下面按**現在檢查一次試試**。有快過期的東西的話，開了通知的手機會馬上收到。

## 使用小提醒

- **照片**會自動壓縮後存起來。本機模式下手機的儲存空間有限（約數十張照片），用 Firebase 就沒這個問題。
- **備份**：設定 → 匯出備份，會存成一個 `.json` 檔；換手機時用「匯入備份」還原。
- **更新 App**：推新版本到 `main` 後，把 App 關掉再打開就會拿到新版（圖示要刪掉重新加入主畫面才會換）。
- **設定**在菜單頁左上角的 ⚙️。
- 還沒寫做法的菜會顯示「待補做法」，點進去按「編輯」補上就好。

## 在電腦上試跑

```bash
npx http-server -c-1 .
# 打開 http://localhost:8080
```
