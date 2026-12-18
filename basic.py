import os
from dotenv import load_dotenv
import streamlit as st
from langchain_openai import ChatOpenAI
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from langchain_core.chat_history import InMemoryChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")

st.set_page_config(page_title="Python Expert Chatbot", page_icon="🐍")
st.title("Python Expert Chatbot")

llm = ChatOpenAI(temperature=0.7, model="gpt-4o-mini", openai_api_key=api_key)

# Send a single prompt to the model
prompt_template = ChatPromptTemplate.from_messages(
    [   
        ("system", "You are a python expert and will answer questions about programming."),
        ("user", "Explain {question}"),
        MessagesPlaceholder(variable_name="history")
    ]
)
#formatted_prompt = prompt_template.format_messages(question="the difference between a list and a tuple in Python.")
#response = llm.invoke(formatted_prompt)
# Print the full AIMessage object and just the text content
#print("Full response:", response)
#print("\nText only:", response.content)

# 1. Build a chain: prompt -> llm -> plain text string
chain = prompt_template | llm | StrOutputParser()

# 2. Invoke the entire chain in a single call
#answer = chain.invoke({"question": "the difference between a list and a tuple in Python."})
#answer = chain.stream({"question": "the difference between a list and a tuple in Python."})
#rint("Answer type:", type(answer))
#rint("\nText only:", answer)

#create a inmemory store to keep track of the conversation history session
store = {}
""" 
def get_session_history(session_id: str) -> InMemoryChatMessageHistory:
    if session_id not in store:
        store[session_id] = InMemoryChatMessageHistory()
    return store[session_id]
 """

# 3. Wrap the chain so it automatically reads/writes history
""" chain_with_memory = RunnableWithMessageHistory(
    chain,
    get_session_history,
    input_messages_key="question",
    history_messages_key="history",
) """

# Choose a session ID (all calls with the same ID share memory)
config = {"configurable": {"session_id": "demo_session"}}

# First turn
""" print("Turn 1:")
for chunk in chain_with_memory.stream(
    {"question": "What is the difference between a list and a tuple in Python?"},
    config=config,
):
    print(chunk, end="", flush=True)
print()

# Second turn — references the previous answer without repeating the topic
print("Turn 2 (testing memory):")
for chunk in chain_with_memory.stream(
    {"question": "Which of one of those is used for immutable data structures?"},
    config=config,
):
    print(chunk, end="", flush=True)
print() """

# Plain Python list to hold prior HumanMessage / AIMessage objects
""" history: list[BaseMessage] = []

print("Python Expert Chatbot (type 'exit' or 'quit' to stop)\n")

while True:
    try:
        user_input = input("You: ")
        if user_input.lower() in ["exit", "quit"]:
            print("Exiting the chatbot. Goodbye!")
            break

        # Stream the response from the chain with memory
        chunks: list[str] = []
        print("Bot: ", end="", flush=True)
         for chunk in chain_with_memory.stream(
            {"question": user_input},
            config=config,
        ):
        for chunk in chain.stream({"history": history, "question": user_input}):
            text = str(chunk)
            chunks.append(text)
            print(text, end="", flush=True)
        full_reply = "".join(chunks)
        print()  # New line after the bot's response
    except KeyboardInterrupt:
        print("Exiting the chatbot. Goodbye!")
        break
    
    # Save both sides of the turn for the next loop iteration
    history.append(HumanMessage(content=user_input))
    history.append(AIMessage(content=full_reply)) """
    
if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    role = "user" if isinstance(msg, HumanMessage) else "assistant"
    with st.chat_message(role):
        st.markdown(str(msg.content))

if prompt := st.chat_input("Ask a Python question..."):
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        stream = chain.stream({"history": st.session_state.messages, "question": prompt})
        reply = st.write_stream(stream)  # natively reads LangChain streams

    reply_text = reply if isinstance(reply, str) else str(reply)
    st.session_state.messages.append(HumanMessage(content=prompt))
    st.session_state.messages.append(AIMessage(content=reply_text))