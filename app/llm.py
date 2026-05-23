import json
import re
import time
import ollama


class LocalLLM:
    def __init__(self, model="llama3"):
        self.model = model

    def generate(self, prompt, retries=3):
        for attempt in range(retries):
            try:
                response = ollama.chat(
                    model=self.model,
                    messages=[
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ]
                )

                content = response["message"]["content"]

                if content:
                    return content

            except Exception:
                if attempt < retries - 1:
                    time.sleep(2)
                    continue

                return "ERROR: LLM request failed"

        return "ERROR: LLM request failed"

    def generate_json(self, prompt):
        raw = self.generate(prompt)

        if raw.startswith("ERROR:"):
            return None

        try:
            return json.loads(raw)
        except Exception:
            pass

        try:
            match = re.search(r"\{.*\}", raw, re.DOTALL)

            if match:
                return json.loads(match.group())
        except Exception:
            pass

        return None