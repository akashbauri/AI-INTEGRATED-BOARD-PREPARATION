import os
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from engine import read_file, split_text, word_export, pdf_export

def test_files():
    text = "Short. " + "x"*1100 + ". " + "y"*2000 + " END"
    chunks = list(split_text(text))
    assert chunks[-1].endswith("END") and len(chunks)<10
    for suffix, data in [('txt',b"Water cycle"),('docx',word_export("Title","Water cycle")),('pdf',pdf_export("Title","Water cycle"))]:
        assert "Water cycle" in read_file("chapter."+suffix,data)[1][0][1]
    try:
        read_file("bad.pdf",b"broken")
    except ValueError:
        pass
    else:
        raise AssertionError

def test_session():
    with patch.dict(os.environ,GROQ_API_KEY="",GROQ_MODEL="llama-3.3-70b-versatile"):
        app = AppTest.from_file("app.py",default_timeout=15).run()
        assert not app.exception and app.main.title[0].value == "Teacher AI"
        assert app.main.button[0].label == "Run" and app.sidebar.selectbox
        app.checkbox[0].check().run()
        app.button[0].click().run()
        assert "transpiration" in app.session_state["work"][0][2]
        app.selectbox[0].select("Notes").run()
        app.button[0].click().run()
        assert app.warning and not app.exception
        with patch.dict(os.environ,GROQ_API_KEY="test"),patch("groq.Groq") as client:
            send = client.return_value.chat.completions.create
            send.return_value.choices[0].message.content = "Practice notes"
            app.run()
            app.selectbox[0].select("Notes").run()
            app.button[0].click().run()
            assert not app.exception and "transpiration" in send.call_args.kwargs["messages"][1]["content"]
            assert app.session_state["work"][0][2]=="Practice notes"
            assert send.call_args.kwargs["model"]=="openai/gpt-oss-20b"
            import httpx, groq
            response = httpx.Response(404,request=httpx.Request("POST","https://example.com"))
            client.return_value.models.list.return_value.data = [type("Model",(),{"id":"openai/gpt-oss-120b"})()]
            send.side_effect = [groq.NotFoundError("missing",response=response,body={}),send.return_value]
            app.button[0].click().run()
            assert not app.exception and send.call_args.kwargs["model"]=="openai/gpt-oss-120b"
        app.sidebar.button[-1].click().run()
        assert not app.session_state["work"] and not app.exception

if __name__=="__main__":
    test_files()
    test_session()
    print("Passed")
