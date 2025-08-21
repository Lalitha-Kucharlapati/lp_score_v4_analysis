# LP Score v4 - Validation & Analysis Project  

This project is about checking if the **final LP score** (`aggregated_lp_score`) for each wallet is correctly calculated from its detailed parts like pool scores, category scores, and components.  

---

## 🔍 What I Did
1. **Reconstructability**  
   Tried to rebuild the final score using the pool/category breakdowns and then compared it with the given aggregated score.  
   → Result saved in: `reconstructability.csv`

2. **Component Coherence**  
   Verified if the sub-scores inside each pool add up correctly to the pool totals.  
   → Result saved in: `component_coherence.csv`

3. **Category Breakdown Audit**  
   Checked if the category scores (like `stable-stable`, `stable-volatile`, etc.) actually match the final score when added together.  
   → Result saved in: `category_audit.csv`

4. **Anomalies**  
   Highlighted wallets where the scores didn’t match as expected.  
   → Result saved in: `anomalies.csv`

---

## ⚙️ How to Run
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Put your dataset (CSV file) in the `data/` folder.  

3. Run the analysis:
   ```bash
   python run_analysis.py
   ```

---

## 📂 Outputs
After running, you’ll find these in the `outputs/` folder:

- **`reconstructability.csv`** → shows if the final score can be reconstructed and the error values.  
- **`component_coherence.csv`** → checks if pools are internally consistent.  
- **`category_audit.csv`** → checks if category totals align with the final score.  
- **`anomalies.csv`** → lists rows that look suspicious (big mismatches).  
- **`report.md`** → a Markdown report summarizing all results with charts.  

---

## 📝 Notes
- Sometimes the numbers don’t perfectly add up. This might be because the real formula uses hidden weights or extra adjustments.  
- The project is about validating consistency, not about finding the “exact secret formula.”  
- This work is done as part of the assignment, so the explanations are kept simple.  
