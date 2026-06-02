import asyncio

from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from typing import Optional
from dotenv import load_dotenv
import os
from ..mcp.client.client import client as mcp_client
from langchain_core.utils.function_calling import convert_to_openai_tool
from langchain_openai import ChatOpenAI
from .schimas import RouteDecision

load_dotenv()

groq_api_key=os.getenv('GROQ_API_KEY')
openrouter_api_key=os.getenv('OPENROUTER_API_KEY')


class LLMs:
    def __init__(
        self,
        chat_model1:str='llama-3.3-70b-versatile',
        chat_model2:str="qwen3.5:0.8b",
        summrization_llm:str="qwen2.5:0.5b",
        temperature: float = 0.7,
        base_url: str = "http://localhost:11434"
    ):
        """
        A reusable client wrapper for LangChain-Ollama models.
        """
        self.chat_model1=chat_model1
        self.chat_model2=chat_model2
        self.summrization_llm=summrization_llm
        self.temperature=temperature
        self.base_url=base_url

        self._model1:Optional[ChatGroq]=None
        self._model2:Optional[ChatOllama]=None
        self._model3:Optional[ChatOllama]=None
        self._model4:Optional[ChatOpenAI]=None

        self._async_model1:Optional[ChatGroq]=None
        self._model_lock = asyncio.Lock()

    @property
    def model1(self) ->ChatGroq:
        """Returns the structured Chat model instance."""
        if self._model1 is None:
            self._model1=ChatGroq(
                model=self.chat_model1,
                temperature=self.temperature,
                api_key=groq_api_key
            )
        return self._model1
    
    @property
    def model2(self) ->ChatOllama:
        """Returns the structured Chat model instance."""
        # print("called")
        if self._model2 is None:
            self._model2=ChatOllama(
                model=self.chat_model2,
                temperature=self.temperature,
                # base_url=self.base_url
            )
        return self._model2
    
    @property
    def model3(self) ->ChatOllama:
        """Returns the structured Chat model instance."""
        if self._model3 is None:
            self._model3=ChatOllama(
                model=self.summrization_llm,
                temperature=self.temperature,
                # base_url=self.base_url
            )
        return self._model3
    
    @property
    def model4(self) -> ChatOpenAI:
        if self._model4 is None:
            self._model4 = ChatOpenAI(
                model="google/gemini-2.5-flash-lite",
                temperature=self.temperature,
                api_key=openrouter_api_key,
                base_url="https://openrouter.ai/api/v1",
            ).with_structured_output(RouteDecision)

        return self._model4
    
    # assync model
    async def get_tools(self):
        tools=await mcp_client.get_tools()
        return tools
    
    
    async def async_model1_with_tools(self) -> ChatGroq:

        if self._async_model1:
            return self._async_model1
    
        async with self._model_lock:
    
            # if self._async_model1:
            #     return self._async_model1
    
            tools = await mcp_client.get_tools()

            print("\n=== TOOLS ===")
            for tool in tools:
                print(tool)
            print("=============\n")
    
            model = ChatGroq(
                model=self.chat_model1,
                temperature=self.temperature,
                api_key=groq_api_key
            )
    
            self._async_model1 = model.bind_tools(tools=tools)
    
            return self._async_model1
        
    