# ChartProof
### Review the claims a PDF revision changed, not every page.

ChartProof is a review workspace for research, analytics, and editorial teams. Drop in an original PDF and its revision. ChartProof links recurring claims to their charts, tables, and method notes, then points reviewers to before-and-after evidence. It never publishes a change or treats an AI suggestion as approval.

**Input:** Two related PDF editions.  
**Output:** A review queue with source pages and highlighted regions, plus an audit trail of human approvals.  
**Model:** Muse Ember through the Meta Model API, used on an explicit evidence review.

[Try the sample review](https://chartproof-sample-review.yeon971105.chatgpt.site) | [Watch the demo](https://youtu.be/iyH-qt2ogbs) | [See the benchmark](Benchmark-Summary.json)

## Try it locally

The video runs through the **Sessions** workspace. The public sample review opens the original and revised Redfern Transit evidence without installing anything. It replays a recorded Muse Ember result; it does not accept new uploads or make a live model call. The local address below only works after you start ChartProof on your computer.

1. Follow [Run locally](#run-locally), then open `http://127.0.0.1:8000/sessions` in your browser.
2. In **Sessions**, load the synthetic [original](Sample-Original.pdf) and [revision](Sample-Revision.pdf). Inspect **Summary**, then **Review**. Open a source link to compare the evidence at its original position.
3. To reproduce the publisher example, use the official ONS household-income-inequality bulletin for the financial year ending 2021: [original, Figure 4 on p. 8](https://www.ons.gov.uk/peoplepopulationandcommunity/personalandhouseholdfinances/incomeandwealth/bulletins/householdincomeinequalityfinancial/financialyearending2021/previous/v1/pdf#page=8) and [corrected, Figure 4 on p. 9](https://www.ons.gov.uk/peoplepopulationandcommunity/personalandhouseholdfinances/incomeandwealth/bulletins/householdincomeinequalityfinancial/financialyearending2021/pdf#page=9). In **Review**, choose **Check public chart with Muse Ember**. This step requires an approved key and exact publisher PDF bytes.

The local demo does not make a model call. The ONS example is a single verified workflow, not evidence of broad publisher or PDF-layout coverage.

## What Muse Ember does

Local code aligns related sources and produces bounded, source-located evidence packets. With explicit consent, Muse Ember checks those packets for changed plotted values, contradictory wording, and changes to who or what is counted. The app checks the returned evidence IDs and leaves approval to the reviewer.

| Step | Responsibility |
| --- | --- |
| Locate, align, and crop source evidence | Local document parser |
| Propose which claims need re-review and why | Muse Ember |
| Validate references and show the original regions | Local code |
| Approve or hold claims | Human reviewer |

Do not send confidential or personal documents to the model. Configure approved credentials only in your private server environment.

## Evidence and limits

The [recorded live benchmark](Benchmark-Summary.json) contains **25 synthetic PDF revision pairs**, **100 review-needed items**, and **50 controls**. It started with PDF bytes, not pre-injected evidence.

| Metric | Recorded result |
| --- | ---: |
| Review-needed cases found, with both source pages and revised citations | **99 / 100** |
| Clean controls correctly left unflagged | **50 / 50** |
| False flags among these controls | **0 / 50** |
| Exact source-location match for extraction and pairing | **150 / 150** |

One review-needed case was missed. These are controlled synthetic results, not expected accuracy on real documents. Human review time and real-world false-positive rates have not been established. [Case scores](Benchmark-Case-Scores.csv) and the scoring script in the source archive are included. Offline rescoring verifies the frozen hashes and recorded observations without calling Meta:

~~~bash
python -m scripts.benchmark_chartproof_product_final score
~~~

## Run locally

Download and unpack [the full source archive](ChartProof-Source.zip), then open the ChartProof folder in your terminal.

Prerequisites: Python 3.11 or newer and Tesseract OCR with English language data. Install dependencies from your platform's lockfile. Linux/macOS:

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.lock
python -m pip check
bash run.sh
~~~

Windows PowerShell, using 64-bit Python 3.11:

~~~powershell
py -3.11 -m venv .venv-win
.\.venv-win\Scripts\python.exe -m pip install -r requirements-windows.lock
.\run.ps1 -Tesseract "C:\Program Files\Tesseract-OCR\tesseract.exe"
~~~

The Windows launcher intentionally starts in local-only mode. To enable an approved live review, supply MODEL_API_KEY and HACKATHON_LIVE_APPROVED=true through a secure environment, then launch **python -m uvicorn app.main:app --host 127.0.0.1 --port 8000** from the activated environment. Set CHARTPROOF_TESSERACT to your Tesseract path on Windows if needed. No credit is needed to open the workspace or rescore the recorded benchmark.

## Test scope

The public snapshot includes the core editor, benchmark inputs and scoped tests. Other development tests may expect publisher or research fixtures that are not redistributed. Run the core test selection with pytest available in the local environment:

~~~bash
python -m pytest tests/test_budget_guard.py tests/test_budget_regressions.py tests/test_revision_editor.py tests/test_revision_editor_chart_live.py tests/test_revision_editor_visual_map.py -q
~~~

## References

- [Muse Ember model documentation](https://dev.meta.ai/docs/muse-ember)
- [Muse Ember Hackathon](https://events.cerebralvalley.ai/e/muse-ember-hackathon)
- [Federal Reserve June 2025 Summary of Economic Projections](https://www.federalreserve.gov/monetarypolicy/files/fomcprojtabl20250618.pdf) informs the clearly marked teaching fixtures.

- [Federal Reserve September 2025 Summary of Economic Projections](https://www.federalreserve.gov/monetarypolicy/files/fomcprojtabl20250917.pdf) is retained with the June release for the editor integration tests.

