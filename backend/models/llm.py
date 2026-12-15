from __future__ import annotations

import os
import time
from typing import Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types


load_dotenv()


class LLMClient:
    """Central Gemini client used by Campus Mind."""

    def __init__(self) -> None:

        self.api_key = os.getenv("GEMINI_API_KEY")

        if not self.api_key:
            raise RuntimeError(
                "GEMINI_API_KEY is not configured in the .env file."
            )

        self.client = genai.Client(
            api_key=self.api_key
        )

        # Primary model
        self.model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.8-flash"
        )

        # Optional fallback models
        fallback_models = os.getenv(
            "GEMINI_FALLBACK_MODELS",
            "gemini-3.6-flash,gemini-3.5-flash-lite"
        )

        self.fallback_models = [
            model.strip()
            for model in fallback_models.split(",")
            if model.strip()
        ]

        # Number of attempts for temporary errors
        self.max_retries = 3

    # =========================================================
    # GENERATE
    # =========================================================

    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: int = 2048,
        temperature: float = 0.4,
        json_mode: bool = False,
    ) -> str:

        if not prompt.strip():
            raise ValueError(
                "Prompt cannot be empty."
            )

        config_kwargs = {
            "temperature": temperature,
            "max_output_tokens": max_tokens,
        }

        if system_prompt:
            config_kwargs[
                "system_instruction"
            ] = system_prompt

        if json_mode:
            config_kwargs[
                "response_mime_type"
            ] = "application/json"

        config = types.GenerateContentConfig(
            **config_kwargs
        )

        # -----------------------------------------------------
        # Build model list
        # -----------------------------------------------------

        models_to_try = [
            self.model
        ]

        for fallback in self.fallback_models:

            if fallback not in models_to_try:
                models_to_try.append(
                    fallback
                )

        last_error = None

        # -----------------------------------------------------
        # Try each model
        # -----------------------------------------------------

        for model_name in models_to_try:

            for attempt in range(
                1,
                self.max_retries + 1
            ):

                try:

                    print(
                        f"Trying Gemini model: "
                        f"{model_name} "
                        f"(attempt {attempt}/"
                        f"{self.max_retries})"
                    )

                    response = (
                        self.client.models.generate_content(
                            model=model_name,
                            contents=prompt,
                            config=config,
                        )
                    )

                    result = getattr(
                        response,
                        "text",
                        None
                    )

                    if not result:

                        raise RuntimeError(
                            "Gemini returned an empty response."
                        )

                    print(
                        f"Gemini SUCCESS using "
                        f"{model_name}"
                    )

                    return result.strip()

                except Exception as exc:

                    last_error = exc

                    error_text = str(
                        exc
                    ).lower()

                    print(
                        f"Gemini error using "
                        f"{model_name}: {exc}"
                    )

                    # -------------------------------------------------
                    # Temporary server / availability errors
                    # -------------------------------------------------

                    temporary_error = any(
                        keyword in error_text
                        for keyword in [
                            "503",
                            "unavailable",
                            "high demand",
                            "429",
                            "resource exhausted",
                            "500",
                            "502",
                            "504",
                            "deadline exceeded",
                        ]
                    )

                    if temporary_error:

                        if attempt < self.max_retries:

                            wait_time = 2 ** (
                                attempt - 1
                            )

                            print(
                                f"Gemini temporarily "
                                f"unavailable. "
                                f"Retrying in "
                                f"{wait_time} seconds..."
                            )

                            time.sleep(
                                wait_time
                            )

                            continue

                        print(
                            f"Model {model_name} "
                            f"failed after "
                            f"{self.max_retries} "
                            f"attempts."
                        )

                        break

                    # -------------------------------------------------
                    # Non-temporary error
                    # -------------------------------------------------

                    print(
                        f"Non-retryable error "
                        f"from {model_name}."
                    )

                    break

        # ---------------------------------------------------------
        # All models failed
        # ---------------------------------------------------------

        raise RuntimeError(
            "Gemini API request failed after "
            "trying all configured models. "
            f"Last error: {last_error}"
        ) from last_error