# Demo recording checklist

1. Attach the USB and confirm `ROADSHIELD_STORAGE_ROOT` points to the dedicated workspace. Run `PYTHONPATH=. .venv/bin/uvicorn backend.fastapi_app:app --host 127.0.0.1 --port 8765` or `PYTHONPATH=. .venv/bin/streamlit run app.py --server.port 8501`.
2. Open the local dashboard at `http://127.0.0.1:8765`. Use 1440×900 or 1920×1080 with browser zoom near 100%. Hide notifications and unrelated personal tabs.
3. Prepare the Overview, Digital Twin, Scenario Builder, Safety Intelligence, Infrastructure Optimizer and Data Intelligence pages. Use the Streamlit interface for these named pages; the lightweight web dashboard shows the same source reports.
4. Choose a **new** seed, such as 1201, for any live run. Reusing an existing run ID is intentionally refused to protect saved artifacts. Allow about a few seconds for SUMO.
5. Record at most two minutes. Read `demo_script.md` at normal pace. Show the actual interface, not slide-only narration. Keep the SSM limitation and the conditional width/cost assumption visible.
6. On Ubuntu, OBS Studio can capture the browser window and microphone. Export an H.264 MP4 named `Card_03_Demo_Video.mp4`. Confirm the file plays, the sound is intelligible, the duration is ≤2:00, and no personal files or notifications appear.
7. A video has **not** been recorded automatically by this project. Add a video file only after recording and review.

