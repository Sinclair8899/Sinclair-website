---
title: "My AI Assistant Corrected Itself. The Parts List Didn’t."
date: 2026-11-25
draft: false
tags: ["ai-reliability", "ai-agent", "physical-ai", "human-computerinteraction", "evidence-based-ai"]
description: "The parts had been ordered from Germany through a Taiwanese importer. They cost approximately NT$32,000, and they could not be returned."
canonical: "https://medium.com/@sinclairhuang/my-ai-assistant-corrected-itself-the-parts-list-didnt-39977267c676?source=rss-1f713d63bb6a------2"
cta: "subscribe"
---

What a BMW repair taught me about AI corrections, real-world evidence, and decisions that cannot be undone.

By Po-Sung(Sinclair) Huang

*Seven conditional reminders in the archived AI record. NT$32,000 in non-returnable parts. The missing step before payment.*

The technician was preparing to install two new rear air springs on my BMW when he found something that did not belong in the order: **steel coil springs already fitted to the car**. The rear suspension was not air-sprung. He stopped the installation and called me.

The parts had been ordered from Germany through a Taiwanese importer. They cost approximately **NT$32,000**, and they could not be returned.

*Author’s disclosure: This story is grounded in my firsthand experience and an archived research record. AI tools assisted with structuring, drafting, and editing the English account and with conceptual illustrations. The interpretation and decisions about publication remain mine.*

What startled me was not simply that an AI assistant had been wrong. I had challenged its suspension claim, and it had **acknowledged the mistake**. Yet its later parts list presented rear air springs as verified. The correction happened in the conversation; it did not govern the purchase recommendation.

That gap is the story — and, I believe, a useful design question for the next generation of AI.

### A correction that failed to travelI have used AI extensively to understand an ageing BMW X6. My goal was not to substitute a chatbot for a mechanic. It was to reduce the information imbalance I often felt as a customer: to understand the choices, ask better questions, compare sources, and decide more intelligently about costly repairs.

Early in 2026, replacement dampers had not resolved the ride harshness I was trying to understand. Springs became one possible explanation. But the vehicle family came in different rear-suspension configurations. For my actual car, this was a factual question, not an exercise in finding a plausible part number.

On 26 February, I asked one AI assistant to review a research report from another. The original report had described **both coil-spring and self-levelling air-spring possibilities** and offered ways of distinguishing them. The reviewing assistant replaced that qualified answer with an absolute claim: cars of this type were air-sprung at the rear.

I challenged the claim with the fitment information for the dampers installed on my vehicle, which **excluded air suspension**. The assistant accepted the correction. Its recorded reply included the words: **“my earlier statement was wrong.”**

The following day, I pasted a summary into the dialogue. **As I recall, it likely came from one of several AI “Deep Research” reports** I had commissioned using background information I supplied; I often brought such reports to another assistant for critical evaluation. I cannot identify the exact originating report with certainty. The summary repeated the rear-air-suspension premise without the earlier qualification. Rather than checking it against its earlier correction and the conflicting damper-fitment evidence, the reviewing assistant treated it as confirmation. **Seeking cross-model evaluation was part of my research process; agreement across AI outputs was not, by itself, verification of the physical configuration.**

It later produced a spring-lookup script and reports. Its own script distinguished the coil-spring configuration from a car equipped with self-levelling suspension. Its report included coil-spring tables and cited the damper exclusion. Yet its rear parts recommendation was marked **“ETK verified.”** The program had run; the vehicle’s installed configuration had not thereby been established.

Here is the essential evidence trail, shortened from the archived sequence rather than presented as a fabricated chat screenshot:

***Correction:**** “my earlier statement was wrong.”
****Conflicting fitment evidence:**** “Excl. Air Suspension.”
****Later parts-list status:**** “ETK verified.”*

A technically convincing explanation can contain its own contradiction. The harder problem is whether the assistant will **carry that contradiction into every downstream recommendation that depends on it**.

### Seven reminders. No purchase checkpoint.The archived, separately traced pre-order AI sequence is remarkable for something it *did* contain: caution. In **seven assistant responses**, checking the rear configuration was proposed, and the associated advice was expressed conditionally — if the car was air-sprung, one route; if it had coil springs, another.

But as the discussion moved into product comparisons, supplier messages and the quotation, those conditions disappeared from the subsequent responses. The assistant could help with the mechanics of ordering while the decisive question — **which suspension was actually fitted?** — remained unresolved in the purchase record.

Those seven are **responses in a provisional, first-pass transcript coding**, not seven independent physical inspections. They are certainly not a tally of all my real-world verification. I consulted repair shops, importers, people familiar with BMW parts, and multiple AI assistants; much of that happened by phone or face-to-face. The archived chat cannot reconstruct every question asked or every observation made.

My account is not that I casually trusted a screen. I investigated extensively. What the evidence does *not* establish is that a configuration-specific answer for this vehicle had been documented and carried into the authorisation of this **non-returnable purchase**.

The technician’s check eventually prevented an incompatible installation. It could not reverse an already-committed order.

### The second repair showed AI’s better sideA few months later, an intermittent parking-brake warning created a different problem. Technicians drove the car while watching all four wheel-speed readings on a diagnostic tool; at the moments observed, the readings looked normal. The workshop suspected the electromechanical parking-brake assembly.

This time an AI assistant argued for **keeping the hypothesis open**. A normal signal during a road test, it explained, does not rule out a brief dropout under another condition. It proposed reading stored faults and carrying out more discriminating tests before exchanging the assembly.

I ultimately authorised the approximately **NT$23,000** exchange as a risk-management decision: I was concerned about the possibility of the brake failing to release away from home, and repeated visits were costly in time. The record does not establish which of the AI-suggested tests were conveyed to or completed by the workshop.

Warnings returned. Later, a cascade involving braking, stability control, tyre-pressure monitoring and all-wheel drive led to a fault indication in the **left-front wheel-speed signal supply**. A wiring repair costing roughly **NT$1,000** was followed by no warning observed through 26 October 2026.

But that outcome does **not** show that the removed parking-brake assembly had been healthy. It was not independently bench-tested in the research record. The right conclusion is **necessity unknown**, not “the workshop wasted NT$23,000.” Nor does a quiet observation period guarantee permanent repair.

The contrast matters: in one episode, a corrected AI error resurfaced as a verified recommendation; in the other, AI offered a way to test a live uncertainty, but a physical decision proceeded for additional human and operational reasons.

### When a premise is retracted, what else should be retracted?I think this is the most interesting product-design question raised by the case. Merely apologising or retaining the prior conversation is not enough.

When an assistant retracts a technical premise, it should be able to identify **which later claims rely on that premise** — a parts list, a supplier message, an estimated cost, an order confirmation — and mark those conclusions as needing re-evaluation.

This is a **design proposal**, not a function tested by the study. Here is what a purchase-time review *might* have displayed:

This would not magically determine the vehicle’s configuration. It would simply make the unresolved condition visible **at the point where a decision becomes expensive and difficult to reverse**. The user could seek specific evidence or knowingly authorise a risk-managed trial. The system’s job is to distinguish those states — not silently promote a hypothesis into a fact.

### Four questions before acting. One after.My working paper develops five evidence-to-action gates. For a reader outside the research literature, I prefer five ordinary questions:

**Before a consequential action:**

**1 — Configuration.** Are we checking *this specific car or machine* — or merely a generic model description?

**2 — Observation.** Was the fault observed under the conditions in which it actually occurs?

**3 — Discrimination.** What test would separate the competing explanations, rather than only produce another plausible story?

**4 — Authorisation.** What remains unverified, what is the cost, can the action be reversed, and who is accepting the risk?

**After acting:**

**5 — Outcome audit.** What would count as fixed, and when should we investigate again — or rationally stop pursuing a residual problem?

These are **not five new chores for every customer**. They are intended for consequential decisions: safety-relevant work, large module exchanges and purchases that cannot be returned. A better assistant should reduce the burden of collecting history and comparing options while preserving the right amount of friction before an irreversible commitment.

### What Physical AI still needs to learnAI already helped me do things that once required specialist access: understand unfamiliar terminology, interrogate alternative diagnoses, compare international suppliers, and record ride vibration with a smartphone. It can be empowering without being infallible. I still use it.

I also used the Phyphox smartphone app to measure ride vibrations. Four recordings produced 468,355 samples. Yet one AI analysis described a 0.55 g peak as a 370-millisecond body motion. Reanalysis showed that the cited peak occupied just one sample at 100 Hz — approximately 10 milliseconds. The experiment taught me an important distinction: collecting physical data is not the same as correctly interpreting the physical event behind it.

I later made additional exploratory recordings, securing the phone much more firmly upright in a padded cup holder and capturing additional measurement channels available in Phyphox. They offer possibilities for richer observations of vehicle motion, but they were not incorporated into the published four-run analysis or used to validate its conclusions. I deliberately kept the paper within a manageable scope and closed that phase of the research instead of extending the investigation indefinitely. The later measurements may be useful for a separate, more controlled study in the future.

But an assistant on a screen does not see the entire repair shop. It does not automatically know what a technician observed, what was discussed in a call, whether a supplier checked a model-level catalogue or the actual installed part, or whether a test was performed under the right conditions. Requiring the owner to transcribe an entire life is not a viable solution.

That is why the next step toward reliable Physical AI is not simply more fluent reasoning. It is **better integration between claims, their sources, corrections, physical observations and the actual moment of action**. The assistant should know the difference between “a script produced this number,” “a person reported this configuration,” and “the configuration was verified on this specific vehicle.”

**Seven reminders in the archived AI responses never became one enforceable checkpoint in that purchase process.** The technician caught the mismatch before installation. The unresolved evidence should have been visible earlier, when the non-returnable order was being authorised.

The question I hope designers will pursue is not merely whether AI can provide a convincing answer. It is whether a correction can **change what the system allows itself to recommend next**.

### Author’s NoteI am the owner of the vehicle and the author of the underlying independent working paper. I used several AI assistants as research and consultation tools, including commissioning multiple Deep Research reports and asking other assistants to evaluate them, while seeking advice from technicians, suppliers and other people outside the AI conversations. The article reflects my interpretation of that experience, not an evaluation of an identifiable repair business or a claim that an assistant controlled the physical work. My research interest is in the user experience of human–AI collaboration as decisions cross from digital explanations into real-world action.

### Disclaimer and limits of evidenceThis is a **retrospective, exploratory single-vehicle case**, not a controlled experiment or a validated repair protocol. Selected excerpts above are brief quotations or labels from the archived analysis, not reconstructions presented as actual chat screenshots. The seven-response count comes from an **AI-assisted, first-pass transcript audit** that awaits independent human re-coding; it describes only the archived sequence, not all conversations or verification activities. Phone calls, workshop observations and private correspondence were not all preserved in a public record; absence from the transcript does not prove an action never occurred.

The air-spring order was incompatible with the vehicle’s actual rear configuration. The necessity of the separate parking-brake module exchange remains **unknown**; no causal estimate of AI’s effect on total repair spending is made. Amounts are approximate and owner-reported. An absence of observed warnings through 26 October 2026 is not proof of permanent repair. The initial smartphone recordings had mounting and interpretation limitations; their signals do not independently establish the vehicle’s damping performance. Later, more securely mounted recordings are exploratory follow-up material, not part of the published four-run analysis. The proposed interface and five questions have **not** been prospectively tested. Workshop, supplier and AI-product identities are withheld to focus on the decision process and protect third parties. This article is **not automotive repair advice** and does not attribute negligence or liability to any person or organisation. The underlying working paper is a **preprint, not peer-reviewed research**.

### References- Huang, P.-S. (Sinclair). (2026). *From Plausible Explanation to Physical Verification: Evidence-to-Action Gates in AI-Assisted Automotive Diagnosis*. Working paper v1.3.4, Zenodo. [https://doi.org/10.5281/zenodo.24391389](https://doi.org/10.5281/zenodo.24391389)- Huang, P.-S. (Sinclair). (2026). *Replication Data for: From Plausible Explanation to Physical Verification: Evidence-to-Action Gates in AI-Assisted Automotive Diagnosis*. Harvard Dataverse. [https://doi.org/10.7910/DVN/3LIIB9](https://doi.org/10.7910/DVN/3LIIB9)- Lee, J. D., &amp; See, K. A. (2004). Trust in automation: Designing for appropriate reliance. *Human Factors, 46*(1), 50–80. [https://doi.org/10.1518/hfes.46.1.50_30392](https://doi.org/10.1518/hfes.46.1.50_30392)- Bansal, G., Wu, T., Zhou, J., Fok, R., Nushi, B., Kamar, E., Ribeiro, M. T., &amp; Weld, D. S. (2021). Does the whole exceed its parts? The effect of AI explanations on complementary team performance. *Proceedings of the 2021 CHI Conference on Human Factors in Computing Systems*. [https://doi.org/10.1145/3411764.3445717](https://doi.org/10.1145/3411764.3445717)- Leveson, N. G. (2012). *Engineering a Safer World: Systems Thinking Applied to Safety*. MIT Press. [https://doi.org/10.7551/mitpress/8179.001.0001](https://doi.org/10.7551/mitpress/8179.001.0001)### Further Reading- **Chinese-language case guide:** [AI 說得有道理，何時才足以讓我們採取行動？](https://sinclairhuang.org/research/ai-diagnosis-evidence-gates/)- **Full study and supplementary methodological details:** [Working paper on Zenodo](https://doi.org/10.5281/zenodo.24391389)- **Reproducibility package (de-identified public subset):** [Harvard Dataverse](https://doi.org/10.7910/DVN/3LIIB9)- **Context on appropriate AI reliance:** [Lee &amp; See (2004)](https://doi.org/10.1518/hfes.46.1.50_30392)- **Human–AI team performance and explanation effects:** [Bansal et al. (2021)](https://doi.org/10.1145/3411764.3445717)### HashTags#AIAgents #AIReliability #EvidenceBasedAI #HumanComputerInteraction #PhysicalAI {#references--huang-p-s-sinclair-2026-from-plausible-explanation-to-physical-verification-evidence-to-action-gates-in-ai-assisted-automotive-diagnosis-working-paper-v134-zenodo-httpsdoiorg105281zenodo24391389--huang-p-s-sinclair-2026-replication-data-for-from-plausible-explanation-to-physical-verification-evidence-to-action-gates-in-ai-assisted-automotive-diagnosis-harvard-dataverse-httpsdoiorg107910dvn3liib9--lee-j-d--see-k-a-2004-trust-in-automation-designing-for-appropriate-reliance-human-factors-461-5080-httpsdoiorg101518hfes46150_--bansal-g-wu-t-zhou-j-fok-r-nushi-b-kamar-e-ribeiro-m-t--weld-d-s-2021-does-the-whole-exceed-its-parts-the-effect-of-ai-explanations-on-complementary-team-performance-proceedings-of-the-2021-chi-conference-on-human-factors-in-computing-systems-httpsdoiorg10114534117643445717--leveson-n-g-2012-engineering-a-safer-world-systems-thinking-applied-to-safety-mit-press-httpsdoiorg107551mitpress81790010001-further-reading--chinese-language-case-guide-ai-說得有道理何時才足以讓我們採取行動--full-study-and-supplementary-methodological-details-working-paper-onzenodo--reproducibility-package-de-identified-public-subset-harvard-dataverse--context-on-appropriate-ai-reliance-lee--see2004--humanai-team-performance-and-explanation-effects-bansal-et-al2021-hashtagsaiagents-aireliability-evidencebasedai-humancomputerinteraction-physicalai}

---

*This article was originally published on Medium. [Read the full version with charts and figures →](https://medium.com/@sinclairhuang/my-ai-assistant-corrected-itself-the-parts-list-didnt-39977267c676?source=rss-1f713d63bb6a------2)*