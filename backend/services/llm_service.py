"""
LLM Service for AI-powered resume customization.
Supports Ollama (local) first, with Anthropic Claude as fallback.
"""
import os
from dotenv import load_dotenv
import json

load_dotenv()


def _fix_json_latex_escapes(s: str) -> str:
    r"""Fix invalid JSON escapes: LLM often outputs LaTeX like \documentclass in JSON
    without escaping the backslash. Valid JSON escapes are \", \\, \/, \b, \f, \n, \r, \t, \uXXXX.
    Double any backslash that isn't part of a valid escape."""
    result = []
    i = 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            n = s[i + 1]
            if n in '"\\/bfnrt':
                result.append(s[i])
                result.append(n)
                i += 2
                continue
            if n == "u" and i + 5 <= len(s):
                hex_part = s[i + 2 : i + 6]
                if all(c in "0123456789abcdefABCDEF" for c in hex_part):
                    result.append(s[i : i + 6])
                    i += 6
                    continue
            result.append("\\\\")
            result.append(n)
            i += 2
            continue
        result.append(s[i])
        i += 1
    return "".join(result)


# Lazy imports to avoid requiring both SDKs when using only one
_anthropic_client = None
_openai_client = None


def _get_provider():
    return (os.getenv("LLM_PROVIDER") or "ollama").strip().lower()


def _get_ollama_client():
    global _openai_client
    if _openai_client is None:
        from openai import OpenAI
        base_url = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1").rstrip("/")
        if not base_url.endswith("/v1"):
            base_url = base_url + "/v1" if "/v1" not in base_url else base_url
        _openai_client = OpenAI(base_url=base_url, api_key="ollama")
    return _openai_client


def _get_anthropic_client():
    global _anthropic_client
    if _anthropic_client is None:
        from anthropic import Anthropic
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not set. Set it in .env or use LLM_PROVIDER=ollama")
        _anthropic_client = Anthropic(api_key=api_key)
    return _anthropic_client


class LLMService:
    def __init__(self):
        self.provider = _get_provider()
        if self.provider == "ollama":
            self.model = os.getenv("OLLAMA_MODEL", "llama3.2")
            # Just check we can build the client (don't ping yet)
            _get_ollama_client()
        elif self.provider == "anthropic":
            _get_anthropic_client()
            self.model = "claude-3-5-sonnet-20241022"
        else:
            raise ValueError(f"Unknown LLM_PROVIDER={self.provider}. Use 'ollama' or 'anthropic'.")

    async def update_resume(
        self,
        latex_code: str,
        job_description: str,
        update_type: str = "full"
    ) -> str:
        system_prompt = """You are an expert resume writer and LaTeX specialist. Your task is to update a resume written in LaTeX format to better match a job description.

IMPORTANT RULES:
1. Preserve ALL LaTeX formatting, commands, and structure exactly
2. Only modify the CONTENT (text within sections), not the LaTeX syntax
3. Maintain the same document structure and sections
4. Extract key skills, technologies, and requirements from the job description
5. Update experience bullet points to highlight relevant achievements
6. Update skills section to include keywords from the job description
7. Ensure all LaTeX commands remain intact (\\textbf, \\textit, \\section, etc.)
8. Do not add or remove LaTeX packages or document structure
9. Keep the same formatting style and layout

Return ONLY the updated LaTeX code without any explanations or markdown formatting."""

        user_prompt = f"""Job Description:
{job_description}

Current Resume LaTeX Code:
{latex_code}

Please update the resume LaTeX code to better match the job description. Focus on:
- Incorporating relevant keywords from the job description
- Highlighting matching skills and experiences
- Rewriting bullet points to emphasize relevant achievements
- Ensuring the resume aligns with the job requirements

Return the complete updated LaTeX code."""

        if self.provider == "ollama":
            return await self._update_resume_ollama(system_prompt, user_prompt)
        else:
            return await self._update_resume_anthropic(system_prompt, user_prompt)

    async def _update_resume_ollama(self, system_prompt: str, user_prompt: str) -> str:
        try:
            client = _get_ollama_client()
            response = client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=0.7,
                max_tokens=4096,
            )
            updated_latex = (response.choices[0].message.content or "").strip()
        except Exception as e:
            error_msg = str(e)
            error_lower = error_msg.lower()
            if "connection" in error_lower or "refused" in error_lower or "111" in error_msg:
                raise Exception(
                    "Ollama is not running or not reachable. Start it with: ollama serve. "
                    "Then ensure your model is pulled: ollama pull " + self.model
                )
            if "not found" in error_lower or "404" in error_msg:
                raise Exception(
                    f"Ollama model '{self.model}' not found. Pull it with: ollama pull {self.model}"
                )
            raise Exception(f"Ollama error: {error_msg}")

        return self._strip_markdown_latex(updated_latex)

    async def _update_resume_anthropic(self, system_prompt: str, user_prompt: str) -> str:
        try:
            client = _get_anthropic_client()
            response = client.messages.create(
                model=self.model,
                max_tokens=4096,
                system=system_prompt,
                messages=[{"role": "user", "content": user_prompt}],
                temperature=0.7,
            )
            updated_latex = (response.content[0].text or "").strip()
        except Exception as e:
            error_msg = str(e)
            error_lower = error_msg.lower()
            if "credit balance" in error_lower or "too low" in error_lower or "billing" in error_lower or "upgrade" in error_lower or "purchase" in error_lower:
                raise Exception("Your Anthropic API account has insufficient credits. Please add credits at https://console.anthropic.com/settings/billing")
            if hasattr(e, "status_code"):
                if e.status_code == 401:
                    raise Exception("Anthropic API key is invalid or missing. Set ANTHROPIC_API_KEY in .env or use LLM_PROVIDER=ollama. Get a key from https://console.anthropic.com/")
                if e.status_code == 429:
                    raise Exception("Anthropic API rate limit exceeded. Try again later or use LLM_PROVIDER=ollama for local.")
                if e.status_code == 400 and ("credit" in error_lower or "billing" in error_lower):
                    raise Exception("Your Anthropic API account has insufficient credits. Add credits at https://console.anthropic.com/settings/billing")
            if "api_key" in error_lower or "authentication" in error_lower or "401" in error_msg:
                raise Exception("Anthropic API key is invalid or missing. Set ANTHROPIC_API_KEY in .env or use LLM_PROVIDER=ollama.")
            if "rate limit" in error_lower or "429" in error_msg:
                raise Exception("Anthropic API rate limit exceeded. Try again later.")
            raise Exception(f"LLM service error: {error_msg}")

        return self._strip_markdown_latex(updated_latex)

    def _strip_markdown_latex(self, text: str) -> str:
        if not text.startswith("```"):
            return text
        lines = text.split("\n")
        start_idx = 1
        if len(lines) > 1 and lines[1].strip().startswith("latex"):
            start_idx = 2
        return "\n".join(lines[start_idx:-1])

    async def extract_keywords(self, job_description: str) -> list:
        prompt = f"""Extract the most important keywords, skills, technologies, and requirements from this job description. Return them as a JSON array of strings.

Job Description:
{job_description}

Return only a JSON array, no other text."""

        try:
            if self.provider == "ollama":
                client = _get_ollama_client()
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                    max_tokens=1024,
                )
                keywords_text = (response.choices[0].message.content or "").strip()
            else:
                client = _get_anthropic_client()
                response = client.messages.create(
                    model=self.model,
                    max_tokens=1024,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.3,
                )
                keywords_text = (response.content[0].text or "").strip()

            if keywords_text.startswith("```"):
                keywords_text = keywords_text.split("```")[1]
                if keywords_text.startswith("json"):
                    keywords_text = keywords_text[4:]
            keywords = json.loads(keywords_text)
            return keywords if isinstance(keywords, list) else []
        except Exception:
            return self._simple_keyword_extraction(job_description)

    def _simple_keyword_extraction(self, text: str) -> list:
        tech_keywords = [
            "python", "javascript", "java", "react", "node", "aws", "docker",
            "kubernetes", "sql", "mongodb", "postgresql", "git", "linux",
            "agile", "scrum", "ci/cd", "api", "rest", "graphql", "microservices",
        ]
        text_lower = text.lower()
        return [k for k in tech_keywords if k in text_lower]

    async def get_suggestions(self, latex_code: str, job_description: str) -> list:
        """Get a list of small, applicable suggestions. Each has description, old_fragment, new_fragment."""
        system_prompt = """You are an expert resume writer. Given a resume (LaTeX) and a job description, suggest 5-8 SMALL, FOCUSED edits to better match the job.

CRITICAL: Return a JSON array only. Each item must have:
- "description": one short sentence for the user (e.g. "Add Python to the skills section")
- "old_fragment": the EXACT string from the resume LaTeX to replace (copy-paste, do not invent). Must be a contiguous substring that appears exactly once.
- "new_fragment": the exact replacement text (can include LaTeX commands).

RULES:
- old_fragment and new_fragment must be exact strings that appear in / replace in the given LaTeX.
- Prefer short fragments (one bullet, one line, one phrase). Do not suggest replacing the entire document.
- Preserve LaTeX syntax. For bullets, keep \\item. For sections, keep \\section etc.
- In JSON strings, escape every backslash as \\\\ (e.g. \\documentclass in LaTeX must appear as \\\\documentclass in the JSON).
- Return ONLY the JSON array, no other text or markdown."""

        user_prompt = f"""Job description:
{job_description[:3000]}

Resume LaTeX (excerpt; use exact strings from here for old_fragment):
{latex_code[:12000]}

Return a JSON array of suggestion objects with keys: description, old_fragment, new_fragment."""

        try:
            if self.provider == "ollama":
                client = _get_ollama_client()
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=0.3,
                    max_tokens=2048,
                )
                raw = (response.choices[0].message.content or "").strip()
            else:
                client = _get_anthropic_client()
                response = client.messages.create(
                    model=self.model,
                    max_tokens=2048,
                    system=system_prompt,
                    messages=[{"role": "user", "content": user_prompt}],
                    temperature=0.3,
                )
                raw = (response.content[0].text or "").strip()

            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            raw = raw.strip()
            try:
                suggestions = json.loads(raw)
            except json.JSONDecodeError as je:
                if "escape" in str(je).lower():
                    raw = _fix_json_latex_escapes(raw)
                    suggestions = json.loads(raw)
                else:
                    raise
            if not isinstance(suggestions, list):
                return []
            # Validate and filter: only keep suggestions whose old_fragment is in latex_code
            out = []
            for i, s in enumerate(suggestions):
                if isinstance(s, dict) and "old_fragment" in s and "new_fragment" in s and "description" in s:
                    if s["old_fragment"] in latex_code:
                        s["id"] = str(i)
                        out.append(s)
            return out
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            raise Exception(f"Could not parse suggestions from LLM: {e}")
        except Exception as e:
            error_msg = str(e)
            if "connection" in error_msg.lower() or "refused" in error_msg.lower():
                raise Exception("Ollama is not running. Start it with: ollama serve")
            raise Exception(f"Failed to get suggestions: {error_msg}")

    async def chat(self, latex_code: str, message: str, history: list) -> str:
        """Chat about the resume. Returns assistant reply (plain text)."""
        system_prompt = """You are a helpful resume assistant. The user is editing their LaTeX resume. They may ask for suggestions, wording changes, or general advice. Answer concisely. If they ask for a specific edit, you can describe what to change (e.g. 'In the skills section, add Python'). Do not output full LaTeX unless they ask for a small snippet. Keep replies under 300 words."""

        messages = []
        # Build messages: include current resume context once, then history + new message
        for h in history:
            messages.append({"role": h["role"], "content": h["content"]})
        messages.append({"role": "user", "content": f"[Current resume context - for reference only]\n{latex_code[:4000]}\n\n[User message]\n{message}"})

        try:
            if self.provider == "ollama":
                client = _get_ollama_client()
                response = client.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "system", "content": system_prompt}] + messages,
                    temperature=0.5,
                    max_tokens=1024,
                )
                return (response.choices[0].message.content or "").strip()
            else:
                client = _get_anthropic_client()
                # Anthropic: system + alternating user/assistant
                anthropic_messages = []
                for h in history:
                    anthropic_messages.append({"role": h["role"], "content": h["content"]})
                anthropic_messages.append({"role": "user", "content": f"[Resume context]\n{latex_code[:4000]}\n\n[User]\n{message}"})
                response = client.messages.create(
                    model=self.model,
                    max_tokens=1024,
                    system=system_prompt,
                    messages=anthropic_messages,
                    temperature=0.5,
                )
                return (response.content[0].text or "").strip()
        except Exception as e:
            error_msg = str(e)
            if "connection" in error_msg.lower() or "refused" in error_msg.lower():
                raise Exception("Ollama is not running. Start it with: ollama serve")
            raise Exception(f"Chat failed: {error_msg}")
