from pydantic import BaseModel, Field
from typing import Optional, List, Any
from enum import Enum

class LanguageModelProvider(str, Enum):
    Anthropic = "Anthropic"
    OpenAi = "OpenAi"
    Google = "Google"
    XAi = "XAi"

class CompletionMode(str, Enum):
    Normal = "normal"
    Max = "max"

class CompletionIntent(str, Enum):
    UserPrompt = "user_prompt"
    ToolResults = "tool_results"
    ThreadSummarization = "thread_summarization"
    ThreadContextSummarization = "thread_context_summarization"
    CreateFile = "create_file"
    EditFile = "edit_file"
    InlineAssist = "inline_assist"
    TerminalInlineAssist = "terminal_inline_assist"
    GenerateGitCommitMessage = "generate_git_commit_message"

class CompletionBody(BaseModel):
    thread_id: Optional[str] = None
    prompt_id: Optional[str] = None
    intent: Optional[CompletionIntent] = None
    mode: Optional[CompletionMode] = None
    provider: LanguageModelProvider
    model: str
    provider_request: Any

class ModelRequestUsage(BaseModel):
    amount: int
    limit: Any # Can be UsageLimit

class LlmToken(BaseModel):
    token: str

class CreateLlmTokenResponse(BaseModel):
    token: LlmToken
