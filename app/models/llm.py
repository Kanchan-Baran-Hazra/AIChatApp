from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from typing import Optional
from dotenv import load_dotenv
import os

load_dotenv()

groq_api_key=os.getenv('GROQ_API_KEY')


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