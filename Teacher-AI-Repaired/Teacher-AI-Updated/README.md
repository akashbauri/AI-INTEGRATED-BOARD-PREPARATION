# Teacher AI · Classroom studio

Extract the ZIP. Open a terminal in the folder containing app.py. Tested on Python 3.12.

    python -m pip install -r requirements.txt
    python -m streamlit run app.py

Without keys, select the water cycle sample, choose Find passages and click Run.
For local AI, copy .env.example to .env and insert a fresh Groq key. Restart the app.
For Streamlit Community Cloud upload the extracted project files to GitHub, select app.py as the entry point and put the following in the app's Secrets settings, replacing the sample values.

    GROQ_API_KEY = "replace-me"

Optional web search uses TAVILY_API_KEY. Never upload .env or secrets.toml. Rotate any keys previously shared. Select a model in the sidebar or leave it on auto. Limit public access to avoid unwanted usage charges.

## Changes and limits

The original required FAISS and a transformer model at startup or indexing time. This edition uses local keyword overlap and samples evenly when instructions are blank. It fixes repeated or skipped document chunks and removes the hard-coded model override. Search returns up to six passages even for weak matches. For a long book upload a chapter at a time. Check citations and answer keys before use. Image-only PDFs require OCR first.

AI sends instructions and excerpts to Groq. Web search sends the query to Tavily. Do not upload sensitive student data. Parsed files can remain cached on the server for ten minutes. Clear session resets the upload and previous results. History holds the latest 15 outputs in the session. Word and text support multilingual output. Direct PDF is limited to Western text.

Run python test_app.py before configuring local secrets for offline tests with simulated Groq responses.
