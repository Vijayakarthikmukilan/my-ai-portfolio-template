import streamlit as at 
from groq import Groq 
c = groq.Groq(api_key="YOUR_API_KEY")
ask = lambda p:c.chat.complete(model = "openai/gpt-oss-120b" , 
             message =[{"role" : "user" , "content":p  }]).choices[0].message.content
q = st.text_input("code request " , "write python code  using pandas  df.auto_fix_errors()")
if st.button("Generate code"):
    a = ask(q)
    v= ask("explain the code in detail ")
    st.write(a)
    st.info(v)
if v.lstrip("*").upper().startswith("HALLUCINATION WARNING"):
    with open("hallucination.md" , "a" , encoding ="utf-8") as f:
        f.write(f" ## {q} \n\n{a}\n\n### check the effect\n{v}\n\n")
        st.success("Hallucination warning detected . The code and explanation have been logged to hallucination.md ")