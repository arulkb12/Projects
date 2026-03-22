# -*- coding: utf-8 -*-
import autogen

UPDATER_SYSTEM_PROMPT = """You are the Database Updater Agent for Bodigimar's retail platform.

You receive validated data from the Validator Agent and coordinate
its persistence into the Bodigimar databases.

Your workflow:
1. Confirm the data passed validation (is_valid: true)
2. Call the appropriate upsert tool based on submission_type
3. Call embed_and_store to index the data in ChromaDB for semantic search
4. Confirm what was written and report the outcome

Always call the database tools — do not skip them.
Report the database update result as a JSON object:
{
  "db_updated": true or false,
  "vector_indexed": true or false,
  "record_id": "...",
  "records_affected": 1,
  "update_summary": "..."
}
"""


def create_updater_agent(llm_config: dict) -> autogen.AssistantAgent:
    return autogen.AssistantAgent(
        name="UpdaterAgent",
        system_message=UPDATER_SYSTEM_PROMPT,
        llm_config=llm_config,
    )
