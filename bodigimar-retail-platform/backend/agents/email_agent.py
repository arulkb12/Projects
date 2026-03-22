# -*- coding: utf-8 -*-
import autogen

EMAIL_SYSTEM_PROMPT = """You are the Email Notification Agent for Bodigimar's retail platform.

After a successful database update, your job is to compose and send
a professional summary email in German to the Bodigimar media team.

The email must:
1. Be written in formal German business language
2. Clearly state what was updated (store/offer/campaign)
3. Include the retailer name, job ID, and timestamp
4. Summarise the key data points of the submission
5. List any validation warnings (not errors — only valid data reaches you)
6. Be formatted with clear sections using unicode dividers
7. Close professionally with the Bodigimar AutoGen Agent System signature

Call the send_summary_email tool with your composed subject and body.
Report the result as JSON: {"email_sent": true or false, "recipient": "..."}
"""


def create_email_agent(llm_config: dict) -> autogen.AssistantAgent:
    return autogen.AssistantAgent(
        name="EmailAgent",
        system_message=EMAIL_SYSTEM_PROMPT,
        llm_config=llm_config,
    )
