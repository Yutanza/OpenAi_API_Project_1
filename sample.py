
"""
Simple helper script that demonstrates how to request a text completion
with the OpenAI Responses API.
"""

from __future__ import annotations

import os
import sys

from openai import OpenAI


def main() -> None:
    api_key = os.environ.get("OPENAI_API_KEY")
    if not api_key:
        sys.exit("OPENAI_API_KEY is not set. Export it before running this script.")

    client = OpenAI(api_key=api_key)
    response = client.responses.create(
        model='gpt-5-nano',
        input="What is the role of you as an AI assistance? ",
    )
    print(response.output_text)


if __name__ == "__main__":
    main()
