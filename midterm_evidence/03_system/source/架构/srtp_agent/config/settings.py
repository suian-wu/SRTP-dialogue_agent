from __future__ import annotations

from pathlib import Path

# 路径
ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = ROOT / "data"
CORPUS_DIR = DATA_DIR / "corpus"
OUTPUT_DIR = ROOT / "outputs"

# LLM
LLM_PROVIDER = "deepseek"
LLM_MODEL = "deepseek-chat"
LLM_TEMPERATURE = 0.7
LLM_MAX_TOKENS = 256
LLM_API_KEY = ""  # 通过环境变量或 .env 设置

# 语音
ASR_BACKEND = "whisper"     # "whisper" | "xunfei"
TTS_BACKEND = "edge"        # "edge"    | "xunfei"
WHISPER_MODEL = "small"

# 对话
MAX_TURNS_PER_SESSION = 30
SAFETY_CHECK_ENABLED = True
