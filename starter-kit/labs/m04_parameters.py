"""Module 04: the same question, with different parameters.
Run it from the starter-kit folder:
python labs/m04_parameters.py
"""

import os
import openai
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

load_dotenv()
project = AIProjectClient(
  endpoint=os.environ["AZURE_AI_PROJECT_ENDPOINT"],
  credential=DefaultAzureCredential()
)
client = project.get_openai_client()
deployment = os.environ["MODEL_DEPLOYMENT_NAME"]

QUESTION = "Write one short slogan for a four-season tent.."

def ask(title, question=QUESTION, **options):
    """Send the question twice with the same options and print both answers."""
    print()
    print("===", title, "===")
    for run in (1,2):
        try:
            response = client.responses.create(
                model=deployment,
                input=question,
                **options
            )
            print(f"Run {run}: {response.output_text}")
            print(f"   status: {response.status} | tokens out: {response.usage.output_tokens}")
        except openai.BadRequestError as error:
            print(f"Run {run}: the service said no: {error.message}")
            break

# 1. No options at all. The model uses its defaults.
ask("1. Defaults")

# 2. Reasoning effort: how long the model thinks before it answers.
ask("2. Reasoning: none", reasoning={"effort": "none"})

# 3. Temperature 0: always pick the most likely word. Needs reasoning "none"on this model.
ask("3. Temperature 0", reasoning={"effort": "none"}, temperature=0)

# 4. Temperature 1.5: take more risks with the words.
ask("4. Temperature 1.5", reasoning={"effort": "none"}, temperature=1.5)

# 5. A hard limit on the length of the answer.
ask("5. Max 30 output tokens", question="Explain in detail how to pitch a tent in snow.",
reasoning={"effort": "none"}, max_output_tokens=30)

# 6. Temperature together with reasoning. Expect an error here.
ask("6. Temperature with reasoning", reasoning={"effort": "medium"},temperature=0)

