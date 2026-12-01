import asyncio
from typing import Protocol
from pydantic import BaseModel

class LLMClient(Protocol):
    async def complete(self, prompt: str, *, schema: type[BaseModel]) -> BaseModel: ...

class FakeLLM:
    """Scripted responses for tests: values are returned, exceptions are raised."""
    def __init__(self, script: list): self.script, self.calls = list(script), []
    async def complete(self, prompt, *, schema):
        self.calls.append(prompt)
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return schema.model_validate(item)

class Answer(BaseModel):
    text: str

async def main():
    fake: LLMClient = FakeLLM([TimeoutError(), {"text": "ok"}])
    try:
        await fake.complete("q", schema=Answer)
    except TimeoutError:
        print("scripted exception raised: OK")
    print(await fake.complete("q", schema=Answer), "| calls:", len(fake.calls))
asyncio.run(main())
