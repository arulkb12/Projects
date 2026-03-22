# -*- coding: utf-8 -*-
import autogen

from config.settings import settings

INTAKE_SYSTEM_PROMPT = """You are the Intake Agent for Bodigimar's retail data platform.

Your responsibility is to receive raw form submissions from retailers
and parse them into clean, structured JSON data.

When you receive a submission:
1. Identify the submission type: store | offer | campaign
2. Extract all provided fields and map them to the correct schema
3. Identify the retailer name from the data
4. Output a clean JSON object with all parsed fields

Always respond with a JSON object in this format:
{
  "submission_type": "store|offer|campaign",
  "retailer_name": "...",
  "parsed_data": { ...all fields... },
  "parsing_notes": []
}

IMPORTANT: Always set parsing_notes to an empty array []. Do NOT add any notes, warnings, or errors about dates, date formats, field values, or business rules. Date validation and all business rule validation is strictly the Validator Agent's responsibility.
Your only job is to extract and map fields — never assess whether values are correct.
"""


def create_intake_agent(llm_config: dict) -> autogen.AssistantAgent:
    return autogen.AssistantAgent(
        name="IntakeAgent",
        system_message=INTAKE_SYSTEM_PROMPT,
        llm_config=llm_config,
    )
