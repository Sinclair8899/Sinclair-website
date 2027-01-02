---
title: "AI 能改寫程式，企業就會離開 CUDA 嗎？"
date: 2027-01-02
weight: 2
topic: "半導體與軟體"
english: "If AI can rewrite code, will companies leave CUDA?"
description: "把程式搬到另一套平台，只是轉換成本中的一筆。誰負責驗證結果、承擔停機風險，也會影響採購決策。"
source: "AMD HIPIFY 技術文件"
sourceurl: "https://rocm.docs.amd.com/projects/HIPIFY/en/latest/index.html"
related: "/blog/2026-04-07-article-4-stress-testing-the-moat-four-threats-that-could-re/"
watch: "客戶第二次採購時，是否把原本穩定運作的工作也移到新平台？持續擴大的正式用量，比首次試用更能說明轉換成本是否已經下降。"
htmlLang: zh-Hant
locale: zh_TW
images: ["/identity/sinclair-huang-share.jpg"]
---
AMD 的 HIPIFY 已經能協助開發者把部分 CUDA 程式轉換成 HIP。假如 AI 再把改寫時間縮短一半，採購主管就會同意換平台嗎？

想像一家每天晚上必須在開工前排好生產計畫的工廠。工程師能讓排程程式在新平台跑起來，生管主管還會追問，遇到急單、缺料和設備臨時停機時，結果是否一樣可靠？如果隔天早上交不出排程，誰來接手？

這些問題會變成兩套系統並行的時間、工程人力和備援成本。即使程式改寫已經很便宜，只要驗證和備援仍然昂貴，折價出售的新硬體就未必能讓客戶搬家。
