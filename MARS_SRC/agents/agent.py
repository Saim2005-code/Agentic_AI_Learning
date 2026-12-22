from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from MARS_SRC.tools.tool import web_search,scrape_url
from MARS_SRC.prompts.reasearch_prompt import ( MARS_SYSTEM_PROMPT,WRITER_SYSTEM_PROMPT,CRITIQUE_SYSTEM_PROMPT )
from dotenv import load_dotenv
from langsmith import Client

load_dotenv()


client = Client()
prompt = client.pull_prompt(
    "hwchase17/structured-chat-agent",
    dangerously_pull_public_prompt=True
)


print(prompt.input_variables)

#model initialization
llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.0
    
)
#1st Agent: Search Agent
def build_search_agent():
    return create_agent(
        model=llm,
        tools=[web_search],
        system_prompt=MARS_SYSTEM_PROMPT
    )

#2nd Agent: Reader/Scraping Agent
def build_scraping_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt=MARS_SYSTEM_PROMPT
    )

writer_prompt = ChatPromptTemplate.from_messages([
    ("system",WRITER_SYSTEM_PROMPT),
    ("human","""
        Research Topic:{topic}
        Collected Research:{research_data}

        Write a comprehensive research report
""")
])

critique_prompt = ChatPromptTemplate.from_messages([
    ("system",CRITIQUE_SYSTEM_PROMPT),
    ("human","""
        Original Research Topic: {topic}
        Research Report: {report}

        Evaluate this report critically
""")
])

writer_chain = writer_prompt | llm | StrOutputParser
critique_chain = critique_prompt | llm | StrOutputParser
