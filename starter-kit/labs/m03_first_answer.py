"""Module 03: the first answer from our own code.
   run it from the starter-kit folder: python labs/m03_first_answer.py
"""

import os
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from dotenv import load_dotenv

# 1. Read the two settigns from the .env file
load_dotenv()
endpoint = os.environ["AZURE_AI_PROJECT_ENDPOINT"]
deployment = os.environ["MODEL_DEPLOYMENT_NAME"]

# 2. Connect to the foundry project. No key: we use the "az login" sign-in.
project = AIProjectClient(
  endpoint=endpoint,
  credential=DefaultAzureCredential()
  )
client = project.get_openai_client()

# 3. Send the instructions and one question to the deployment.
model_instructions= "You are the Gear Guide of Northpine Outfitters, an outdoor shop in Norway. Answer in short, friendly sentences. If you not sure, say so. "
model_input = "I want to sleep in a tent in the Norwegian mountains in February. What should I look for in a tent?"
response = client.responses.create(
  model=deployment,
  instructions=model_instructions,
  input=model_input,
)

# 4. Print the answer, and what it cost in tokents.
print(response.output_text)
print("----------------------")
print("Deployment: ", deployment)
print("Tokens in: ", response.usage.input_tokens, " | Tokens out: ", response.usage.output_tokens)
